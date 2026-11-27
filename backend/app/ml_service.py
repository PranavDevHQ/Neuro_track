import json
import pickle
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import shap
import xgboost as xgb
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from app.config import BASE_DIR, REPO_ROOT

FEATURE_COLS: List[str] = [
    "current_ratio",
    "quick_ratio",
    "debt_to_equity",
    "return_on_assets",
    "net_profit_margin",
    "revenue_growth_3m",
    "payment_delay_days",
    "cash_flow_to_debt",
    "interest_coverage_ratio",
    "working_capital_to_assets",
]

FEATURE_LABELS: Dict[str, str] = {
    "current_ratio": "Current ratio",
    "quick_ratio": "Quick ratio",
    "debt_to_equity": "Debt to equity",
    "return_on_assets": "Return on assets",
    "net_profit_margin": "Net profit margin",
    "revenue_growth_3m": "3M revenue growth",
    "payment_delay_days": "Payment delay (days)",
    "cash_flow_to_debt": "Cash flow to debt",
    "interest_coverage_ratio": "Interest coverage",
    "working_capital_to_assets": "Working capital / assets",
}

KNOWN_LIMITATIONS: List[str] = [
    "Synthetic dataset: generated from a latent health variable in 2_model/generate_dataset.py; metrics demonstrate pipeline mechanics rather than real SME default rates.",
    "Assumed recovery formula: expected_recovery_prob = clip(0.85 - 0.5*risk_score + 0.15*max(cash_flow_to_debt, 0), 0.05, 0.95) is an assumed heuristic, not trained on historical recovery outcomes.",
    "Model alignment: 2_model/train_models.py selects Logistic Regression as best by F1 (0.889), whereas explainability.py and allocation_optimizer.py use XGBoost (F1 0.880) with TreeSHAP; the backend preserves XGBoost + TreeSHAP for exact parity with the allocation pipeline.",
    "Capital discretization: 0/1 knapsack DP rounds requested_capital_lakhs to the nearest 0.5L grid (scale=2) for tractable dynamic programming, matching 2_model/allocation_optimizer.py.",
    "Validation split: random stratified 80/20 split with no temporal column in the synthetic CSV.",
]

CACHE_PATH = BASE_DIR / "app" / "xgb_cache.pkl"


def find_dataset_path() -> Path:
    candidates = [
        REPO_ROOT / "2_model" / "outputs" / "neurotrack_dataset.csv",
        BASE_DIR / "data" / "neurotrack_dataset.csv",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("Could not locate 2_model/outputs/neurotrack_dataset.csv")


def find_metrics_path() -> Path | None:
    candidates = [
        REPO_ROOT / "2_model" / "outputs" / "model_metrics.json",
        BASE_DIR / "data" / "model_metrics.json",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def risk_status(risk_score: float) -> str:
    if risk_score >= 0.7:
        return "critical"
    if risk_score >= 0.4:
        return "watch"
    return "stable"


def compute_recovery_prob(risk_score: float, cash_flow_to_debt: float) -> float:
    """Exact assumed recovery probability formula from 2_model/allocation_optimizer.py."""
    return float(
        np.clip(
            0.85 - 0.5 * risk_score + 0.15 * max(float(cash_flow_to_debt), 0.0),
            0.05,
            0.95,
        )
    )


class NeuroTrackMLService:
    def __init__(self) -> None:
        self.model: xgb.XGBClassifier | None = None
        self.explainer: shap.TreeExplainer | None = None
        self._sentinel_cache: Dict[str, Dict[str, Any]] | None = None

    def ensure_loaded(self) -> None:
        if self.model is not None and self.explainer is not None:
            return

        if CACHE_PATH.exists():
            with open(CACHE_PATH, "rb") as f:
                self.model = pickle.load(f)
        else:
            dataset_path = find_dataset_path()
            df = pd.read_csv(dataset_path)
            model = xgb.XGBClassifier(
                n_estimators=300,
                max_depth=4,
                learning_rate=0.08,
                subsample=0.9,
                colsample_bytree=0.9,
                eval_metric="logloss",
                random_state=42,
            )
            model.fit(df[FEATURE_COLS], df["distress"])
            with open(CACHE_PATH, "wb") as f:
                pickle.dump(model, f)
            self.model = model

        self.explainer = shap.TreeExplainer(self.model)

    def predict_batch(self, df: pd.DataFrame) -> np.ndarray:
        self.ensure_loaded()
        assert self.model is not None
        return self.model.predict_proba(df[FEATURE_COLS])[:, 1]

    def predict_oof(self, df: pd.DataFrame) -> np.ndarray:
        """Compute honest 5-fold out-of-fold risk probabilities without in-sample leakage."""
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        base_clf = xgb.XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.08,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=42,
        )
        probs = cross_val_predict(
            base_clf,
            df[FEATURE_COLS],
            df["distress"],
            cv=cv,
            method="predict_proba",
        )[:, 1]
        return probs

    @staticmethod
    def compute_honest_requested_capital(df: pd.DataFrame) -> np.ndarray:
        """Generate requested_capital_lakhs from sector and balance-sheet size only (no distress label leakage)."""
        rng = np.random.default_rng(42)
        sector_mult = {
            "Manufacturing": 1.25,
            "Construction": 1.20,
            "Logistics": 1.10,
            "Textiles": 1.00,
            "F&B": 0.90,
            "Retail": 0.85,
        }
        base_draws = rng.uniform(3.0, 22.0, size=len(df))
        sector_factors = df["sector"].map(lambda s: sector_mult.get(str(s), 1.0)).to_numpy(dtype=float)
        size_factor = np.clip(1.0 + 0.35 * df["working_capital_to_assets"].to_numpy(dtype=float), 0.75, 1.35)
        cap = np.clip(base_draws * sector_factors * size_factor, 1.0, 40.0)
        return np.round(cap, 1)

    def predict_and_explain_one(self, features: Dict[str, float]) -> Tuple[float, float, List[Dict[str, Any]]]:
        self.ensure_loaded()
        assert self.model is not None and self.explainer is not None

        row_dict = {col: float(features[col]) for col in FEATURE_COLS}
        row_df = pd.DataFrame([row_dict], columns=FEATURE_COLS)
        risk_score = float(self.model.predict_proba(row_df)[0, 1])
        recovery_prob = compute_recovery_prob(risk_score, row_dict["cash_flow_to_debt"])

        sv = self.explainer(row_df)
        vals = np.asarray(sv.values)
        if vals.ndim == 3:
            row_shap = vals[0, :, 1]
        else:
            row_shap = vals[0]

        drivers: List[Dict[str, Any]] = []
        for idx, col in enumerate(FEATURE_COLS):
            drivers.append(
                {
                    "feature": col,
                    "label": FEATURE_LABELS[col],
                    "value": round(float(row_shap[idx]), 4),
                    "feature_value": round(row_dict[col], 4),
                }
            )
        drivers.sort(key=lambda item: abs(item["value"]), reverse=True)
        return risk_score, recovery_prob, drivers

    def run_allocation(
        self,
        candidates_df: pd.DataFrame,
        budget_lakhs: float,
        false_rescue_cost: float = 1.0,
        missed_rescue_cost: float = 1.0,
    ) -> Dict[str, Any]:
        """Exact 0/1 Knapsack DP and Naive risk-only baseline from 2_model/allocation_optimizer.py."""
        flagged = candidates_df[candidates_df["risk_score"] > 0.5].copy()
        if flagged.empty:
            empty_strategy = {
                "n_funded": 0,
                "capital_deployed": 0.0,
                "capital_used": 0.0,
                "expected_value": 0.0,
                "efficiency_pct": 0.0,
                "businesses": [],
            }
            return {
                "budget_lakhs": round(float(budget_lakhs), 2),
                "n_candidates": 0,
                "uplift_pct": 0.0,
                "baseline": empty_strategy,
                "optimizer": empty_strategy,
                "skipped_by_optimizer": [],
                "picked_by_optimizer": [],
            }

        flagged["expected_recovery_prob"] = np.clip(
            0.85 - 0.5 * flagged["risk_score"] + 0.15 * flagged["cash_flow_to_debt"].clip(lower=0),
            0.05,
            0.95,
        )

        scale = 2  # 0.5L resolution matching 2_model/allocation_optimizer.py
        cap = flagged.reset_index(drop=True)
        cap["requested_capital_lakhs"] = (cap["requested_capital_lakhs"] * scale).round() / scale
        cap["expected_value"] = cap["requested_capital_lakhs"] * cap["expected_recovery_prob"]
        if abs(false_rescue_cost - 1.0) < 1e-6 and abs(missed_rescue_cost - 1.0) < 1e-6:
            knapsack_values = cap["expected_value"].values
        else:
            knapsack_values = np.maximum(
                0.0,
                cap["requested_capital_lakhs"].values
                * (
                    cap["expected_recovery_prob"].values * missed_rescue_cost
                    - (1.0 - cap["expected_recovery_prob"].values) * (false_rescue_cost - 1.0) * 0.5
                ),
            )
        weights = (cap["requested_capital_lakhs"] * scale).round().astype(int).values
        values = knapsack_values
        n = len(cap)
        total_cap_needed = float(cap["requested_capital_lakhs"].sum())

        if budget_lakhs >= total_cap_needed:
            selected = list(range(n))
        else:
            W = int(round(budget_lakhs * scale))
            dp = np.zeros((n + 1, W + 1))
            for i in range(1, n + 1):
                w_i, v_i = weights[i - 1], values[i - 1]
                dp[i, :] = dp[i - 1, :]
                if w_i <= W:
                    dp[i, w_i:] = np.maximum(dp[i - 1, w_i:], dp[i - 1, : W - w_i + 1] + v_i)

            selected = []
            w = W
            for i in range(n, 0, -1):
                if dp[i, w] != dp[i - 1, w]:
                    selected.append(i - 1)
                    w -= weights[i - 1]
            selected = sorted(selected)

        optimized = cap.iloc[selected]
        optimized_spend = float(optimized["requested_capital_lakhs"].sum())
        optimized_value = float(optimized["expected_value"].sum())

        # Naive baseline: fund highest risk_score first until budget exhausted
        naive_sorted = cap.sort_values("risk_score", ascending=False)
        naive_spend = 0.0
        naive_value = 0.0
        naive_indices: List[int] = []
        for idx, row in naive_sorted.iterrows():
            if naive_spend + float(row["requested_capital_lakhs"]) <= budget_lakhs + 1e-9:
                naive_spend += float(row["requested_capital_lakhs"])
                naive_value += float(row["expected_value"])
                naive_indices.append(idx)

        naive_df = cap.loc[naive_indices]

        def to_business_list(frame: pd.DataFrame) -> List[Dict[str, Any]]:
            items: List[Dict[str, Any]] = []
            for _, r in frame.iterrows():
                items.append(
                    {
                        "business_id": str(r["business_id"]),
                        "sector": str(r["sector"]),
                        "risk_score": round(float(r["risk_score"]), 4),
                        "requested_capital": round(float(r["requested_capital_lakhs"]), 1),
                        "expected_recovery_prob": round(float(r["expected_recovery_prob"]), 4),
                        "expected_value": round(float(r["expected_value"]), 2),
                    }
                )
            return items

        uplift = ((optimized_value - naive_value) / naive_value * 100.0) if naive_value > 0 else 0.0
        opt_eff = (optimized_value / optimized_spend * 100.0) if optimized_spend > 0 else 0.0
        naive_eff = (naive_value / naive_spend * 100.0) if naive_spend > 0 else 0.0

        baseline_items = to_business_list(naive_df)
        optimizer_items = to_business_list(optimized)
        baseline_ids = {item["business_id"] for item in baseline_items}
        optimizer_ids = {item["business_id"] for item in optimizer_items}

        skipped_by_optimizer = []
        for item in baseline_items:
            if item["business_id"] not in optimizer_ids:
                skipped_by_optimizer.append(
                    {
                        **item,
                        "reason": (
                            f"High risk ({item['risk_score'] * 100:.1f}%) leaves low recovery "
                            f"({item['expected_recovery_prob'] * 100:.1f}%), so Rs {item['requested_capital']:.1f}L "
                            f"buys only Rs {item['expected_value']:.1f}L expected value."
                        ),
                    }
                )

        picked_by_optimizer = []
        for item in optimizer_items:
            if item["business_id"] not in baseline_ids:
                picked_by_optimizer.append(
                    {
                        **item,
                        "reason": (
                            f"Rs {item['requested_capital']:.1f}L request with "
                            f"{item['expected_recovery_prob'] * 100:.1f}% recovery yields "
                            f"Rs {item['expected_value']:.1f}L expected value per rupee."
                        ),
                    }
                )

        return {
            "budget_lakhs": round(float(budget_lakhs), 2),
            "n_candidates": int(len(cap)),
            "uplift_pct": round(float(uplift), 1),
            "baseline": {
                "n_funded": int(len(naive_df)),
                "capital_deployed": round(naive_spend, 1),
                "capital_used": round(naive_spend, 1),
                "expected_value": round(naive_value, 1),
                "efficiency_pct": round(naive_eff, 1),
                "businesses": baseline_items,
            },
            "optimizer": {
                "n_funded": int(len(optimized)),
                "capital_deployed": round(optimized_spend, 1),
                "capital_used": round(optimized_spend, 1),
                "expected_value": round(optimized_value, 1),
                "efficiency_pct": round(opt_eff, 1),
                "businesses": optimizer_items,
            },
            "skipped_by_optimizer": skipped_by_optimizer,
            "picked_by_optimizer": picked_by_optimizer,
        }

    def get_sentinel_quarter(self, cohort_df: pd.DataFrame, quarter: str) -> Dict[str, Any]:
        """Generate strictly causal simulated quarterly history Q1->Q4 (fixed seed, no future info)."""
        self.ensure_loaded()
        assert self.model is not None and self.explainer is not None

        quarters = ["Q1", "Q2", "Q3", "Q4"]
        if quarter not in quarters:
            quarter = "Q4"

        if self._sentinel_cache is None:
            rng = np.random.default_rng(42)
            base_df = cohort_df.reset_index(drop=True).copy()
            n_rows = len(base_df)

            # Causal state initialized at Q1 from starting snapshot (no future info)
            q_frames: Dict[str, pd.DataFrame] = {}
            q_risks: Dict[str, np.ndarray] = {}
            q_shaps: Dict[str, np.ndarray] = {}

            curr = base_df[FEATURE_COLS].copy()
            for q_idx, q_name in enumerate(quarters):
                if q_idx > 0:
                    # Strictly causal transition from previous quarter Q_{t-1} -> Q_t
                    cf_shock = rng.normal(-0.02, 0.10, size=n_rows)
                    delay_shock = rng.normal(1.5, 4.5, size=n_rows)
                    cr_shock = rng.normal(-0.03, 0.14, size=n_rows)
                    npm_shock = rng.normal(-0.005, 0.025, size=n_rows)
                    rev_shock = rng.normal(-0.01, 0.04, size=n_rows)

                    curr = curr.copy()
                    curr["cash_flow_to_debt"] = np.clip(curr["cash_flow_to_debt"] + cf_shock, -0.6, 1.2)
                    curr["payment_delay_days"] = np.clip(curr["payment_delay_days"] + delay_shock, 0.0, 90.0)
                    curr["current_ratio"] = np.clip(curr["current_ratio"] + cr_shock, 0.2, 4.0)
                    curr["quick_ratio"] = np.clip(curr["current_ratio"] - rng.uniform(0.2, 0.5, size=n_rows), 0.1, 3.5)
                    curr["net_profit_margin"] = np.clip(curr["net_profit_margin"] + npm_shock, -0.4, 0.4)
                    curr["revenue_growth_3m"] = np.clip(curr["revenue_growth_3m"] + rev_shock, -0.6, 0.6)

                q_frames[q_name] = curr
                q_risks[q_name] = self.model.predict_proba(curr)[:, 1]
                sv = self.explainer(curr)
                vals = np.asarray(sv.values)
                q_shaps[q_name] = vals[:, :, 1] if vals.ndim == 3 else vals

            cache: Dict[str, Dict[str, Any]] = {}
            for q_idx, q_name in enumerate(quarters):
                prev_name = quarters[max(0, q_idx - 1)]
                items: List[Dict[str, Any]] = []
                for row_i in range(n_rows):
                    risk_now = float(q_risks[q_name][row_i])
                    risk_prev = float(q_risks[prev_name][row_i])
                    delta = risk_now - risk_prev

                    shap_now = q_shaps[q_name][row_i]
                    shap_prev = q_shaps[prev_name][row_i]
                    shap_diff = shap_now - shap_prev

                    # Top 3 SHAP drivers that moved (or largest magnitude in Q1)
                    order = np.argsort(
                        np.abs(shap_now) if q_idx == 0 else np.abs(shap_diff)
                    )[::-1][:3]
                    moved = [
                        {
                            "feature": FEATURE_COLS[c_idx],
                            "label": FEATURE_LABELS[FEATURE_COLS[c_idx]],
                            "delta_shap": round(float(shap_diff[c_idx]), 3),
                            "current_shap": round(float(shap_now[c_idx]), 3),
                        }
                        for c_idx in order
                    ]
                    items.append(
                        {
                            "business_id": str(base_df.loc[row_i, "business_id"]),
                            "sector": str(base_df.loc[row_i, "sector"]),
                            "risk_score": round(risk_now, 4),
                            "prev_risk_score": round(risk_prev, 4),
                            "risk_delta": round(delta, 4),
                            "status": risk_status(risk_now),
                            "top_moved_drivers": moved,
                        }
                    )

                alerts = sorted(items, key=lambda x: x["risk_delta"], reverse=True)[:12]
                cache[q_name] = {
                    "quarter": q_name,
                    "quarters": quarters,
                    "alerts": alerts,
                    "items": items[:50],
                }
            self._sentinel_cache = cache

        return self._sentinel_cache[quarter]


ml_service = NeuroTrackMLService()


def load_model_metrics() -> Dict[str, Any]:
    path = find_metrics_path()
    metrics = {}
    if path is not None:
        with open(path, "r") as f:
            metrics = json.load(f)
    return {
        "metrics": metrics,
        "limitations": KNOWN_LIMITATIONS,
    }
