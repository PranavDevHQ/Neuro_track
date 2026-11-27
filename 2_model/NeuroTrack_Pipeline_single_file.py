"""
=============================================================================
 NEUROTRACK — FULL END-TO-END ML PIPELINE (v2 — hardened, auto-installs deps)
=============================================================================
Run this one file top to bottom:  python3 neurotrack_pipeline_v2.py

This version auto-installs any missing package, wraps every stage in its
own try/except so one failing step (e.g. an old SHAP version) prints a
clear message and the rest of the pipeline still completes, and prints a
full traceback for anything unexpected instead of dying silently.

If it still fails, copy the full printed traceback — that's what's needed
to fix it exactly, rather than guessing.
=============================================================================
"""

import sys, subprocess, importlib

REQUIRED = ["numpy", "pandas", "matplotlib", "scikit-learn", "xgboost", "shap"]
IMPORT_NAMES = {"scikit-learn": "sklearn"}

def ensure_installed():
    for pkg in REQUIRED:
        mod_name = IMPORT_NAMES.get(pkg, pkg)
        try:
            importlib.import_module(mod_name)
        except ImportError:
            print(f"[setup] '{pkg}' not found — installing...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "--quiet"])
            except subprocess.CalledProcessError:
                # some environments (Debian/Ubuntu-managed Python) need this flag
                subprocess.check_call([sys.executable, "-m", "pip", "install", pkg,
                                        "--break-system-packages", "--quiet"])
            print(f"[setup] '{pkg}' installed.")

ensure_installed()

import os, json, base64, pickle, traceback
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # headless backend — must be set before importing pyplot
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                              f1_score, roc_auc_score, confusion_matrix,
                              ConfusionMatrixDisplay, roc_curve)
import xgboost as xgb
import shap

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
np.random.seed(42)

def step(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

# =============================================================================
# STEP 1 — DATASET
# =============================================================================
step("STEP 1 — Generating synthetic SME financial-distress dataset")

N = 8000
sectors = ["Manufacturing", "Retail", "Logistics", "Textiles", "F&B", "Construction"]
rows = []
for i in range(N):
    sector = np.random.choice(sectors)
    health = np.random.normal(0, 1)
    current_ratio = np.clip(1.5 + 0.5*health + np.random.normal(0, 0.3), 0.2, 4.0)
    quick_ratio = np.clip(current_ratio - np.random.uniform(0.2, 0.6), 0.1, 3.5)
    debt_to_equity = np.clip(1.2 - 0.4*health + np.random.normal(0, 0.4), 0.05, 5.0)
    return_on_assets = np.clip(0.05 + 0.04*health + np.random.normal(0, 0.03), -0.3, 0.35)
    net_profit_margin = np.clip(0.06 + 0.05*health + np.random.normal(0, 0.04), -0.4, 0.4)
    revenue_growth_3m = np.clip(0.02 + 0.06*health + np.random.normal(0, 0.05), -0.6, 0.6)
    payment_delay_days = np.clip(15 - 8*health + np.random.normal(0, 6), 0, 90)
    cash_flow_to_debt = np.clip(0.3 + 0.25*health + np.random.normal(0, 0.15), -0.6, 1.2)
    interest_coverage_ratio = np.clip(4 + 2.5*health + np.random.normal(0, 1.5), -2, 15)
    working_capital_to_assets = np.clip(0.2 + 0.15*health + np.random.normal(0, 0.1), -0.4, 0.6)
    distress_logit = (-2.2*health + 0.02*payment_delay_days - 3*cash_flow_to_debt
                       - 1.5*current_ratio*0.3 + np.random.normal(0, 0.8))
    distress_prob = 1 / (1 + np.exp(-distress_logit))
    distress_label = int(distress_prob > np.random.uniform(0.35, 0.55))
    requested_capital_lakhs = round(np.clip(np.random.uniform(2, 25) * (1.3 if distress_label else 0.4), 1, 40), 1)
    rows.append(dict(business_id=f"BIZ{i:05d}", sector=sector,
        current_ratio=round(current_ratio,2), quick_ratio=round(quick_ratio,2),
        debt_to_equity=round(debt_to_equity,2), return_on_assets=round(return_on_assets,3),
        net_profit_margin=round(net_profit_margin,3), revenue_growth_3m=round(revenue_growth_3m,3),
        payment_delay_days=round(payment_delay_days,1), cash_flow_to_debt=round(cash_flow_to_debt,3),
        interest_coverage_ratio=round(interest_coverage_ratio,2),
        working_capital_to_assets=round(working_capital_to_assets,3),
        requested_capital_lakhs=requested_capital_lakhs, distress=distress_label))

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/neurotrack_dataset.csv", index=False)
print(f"Saved {len(df)} rows -> {OUT}/neurotrack_dataset.csv")
print(df["distress"].value_counts(normalize=True))

feature_cols = ["current_ratio","quick_ratio","debt_to_equity","return_on_assets",
                 "net_profit_margin","revenue_growth_3m","payment_delay_days",
                 "cash_flow_to_debt","interest_coverage_ratio","working_capital_to_assets"]
X, y = df[feature_cols].values, df["distress"].values

# =============================================================================
# STEP 2 — TRAIN & EVALUATE MODELS
# =============================================================================
step("STEP 2 — Training KNN / Logistic Regression / Random Forest / XGBoost")

results = {}
best_name = None
xgb_model = None

try:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    scaler = StandardScaler().fit(X_train)
    X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)

    models = {
        "KNN (k=7)": KNeighborsClassifier(n_neighbors=7),
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=8, random_state=42),
        "XGBoost": xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.08,
                                       subsample=0.9, colsample_bytree=0.9,
                                       eval_metric="logloss", random_state=42),
    }

    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    axes = axes.flatten()
    roc_fig, roc_ax = plt.subplots(figsize=(6, 5))

    for idx, (name, model) in enumerate(models.items()):
        scaled = name in ("KNN (k=7)", "Logistic Regression")
        model.fit(X_train_s if scaled else X_train, y_train)
        y_pred = model.predict(X_test_s if scaled else X_test)
        y_prob = model.predict_proba(X_test_s if scaled else X_test)[:, 1]

        acc, prec, rec = accuracy_score(y_test, y_pred), precision_score(y_test, y_pred), recall_score(y_test, y_pred)
        f1, auc = f1_score(y_test, y_pred), roc_auc_score(y_test, y_prob)
        cm = confusion_matrix(y_test, y_pred)
        results[name] = dict(accuracy=round(acc,4), precision=round(prec,4), recall=round(rec,4),
                              f1_score=round(f1,4), roc_auc=round(auc,4))
        ConfusionMatrixDisplay(cm, display_labels=["Stable","Distress"]).plot(ax=axes[idx], colorbar=False)
        axes[idx].set_title(f"{name}\nAcc={acc:.3f}  F1={f1:.3f}")
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        roc_ax.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
        print(f"{name:22s} Acc={acc:.4f}  Prec={prec:.4f}  Rec={rec:.4f}  F1={f1:.4f}  AUC={auc:.4f}")

    fig.subplots_adjust(hspace=0.55, wspace=0.3, top=0.93, bottom=0.07)
    fig.savefig(f"{OUT}/confusion_matrices.png", dpi=140)
    roc_ax.plot([0,1],[0,1],'k--', alpha=0.4)
    roc_ax.set_xlabel("False Positive Rate"); roc_ax.set_ylabel("True Positive Rate")
    roc_ax.set_title("ROC Curves — Model Comparison"); roc_ax.legend()
    roc_fig.tight_layout(); roc_fig.savefig(f"{OUT}/roc_curves.png", dpi=140)
    plt.close("all")

    with open(f"{OUT}/model_metrics.json", "w") as f:
        json.dump(results, f, indent=2)

    best_name = max(results, key=lambda k: results[k]["f1_score"])
    print(f"\nBest model by F1: {best_name}")
    with open(f"{OUT}/best_model.pkl", "wb") as f:
        pickle.dump({"name": best_name, "model": models[best_name], "scaler": scaler,
                     "feature_cols": feature_cols}, f)
    xgb_model = models["XGBoost"]

except Exception:
    print("\n[ERROR] STEP 2 (model training) failed — full traceback below:")
    traceback.print_exc()

# =============================================================================
# STEP 3 — EXPLAINABILITY (TreeSHAP on XGBoost)
# =============================================================================
step("STEP 3 — TreeSHAP explainability on XGBoost")

case_id, probs_all, case_idx = None, None, None
try:
    if xgb_model is None:
        raise RuntimeError("XGBoost model unavailable — Step 2 must have failed. Skipping SHAP.")

    explainer = shap.TreeExplainer(xgb_model)
    X_df = df[feature_cols]
    shap_values = explainer(X_df)

    plt.figure()
    shap.summary_plot(shap_values, X_df, show=False, plot_size=(8,6))
    plt.tight_layout(); plt.savefig(f"{OUT}/shap_summary.png", dpi=140, bbox_inches="tight"); plt.close()

    probs_all = xgb_model.predict_proba(X_df)[:, 1]
    case_idx = int(np.argmax(probs_all))
    case_id = df.iloc[case_idx]["business_id"]

    try:
        # Newer SHAP API
        plt.figure()
        shap.plots.waterfall(shap_values[case_idx], show=False, max_display=8)
        plt.tight_layout(); plt.savefig(f"{OUT}/shap_case_waterfall.png", dpi=140, bbox_inches="tight"); plt.close()
    except Exception:
        # Fallback for older SHAP versions without shap.plots.waterfall
        print("[warn] shap.plots.waterfall unavailable on this SHAP version — using force_plot fallback.")
        plt.figure()
        shap.force_plot(explainer.expected_value, shap_values.values[case_idx],
                         X_df.iloc[case_idx], matplotlib=True, show=False)
        plt.tight_layout(); plt.savefig(f"{OUT}/shap_case_waterfall.png", dpi=140, bbox_inches="tight"); plt.close()

    print(f"Demo case: {case_id}  predicted risk = {probs_all[case_idx]:.3f}")

except Exception:
    print("\n[ERROR] STEP 3 (SHAP explainability) failed — full traceback below:")
    traceback.print_exc()
    print("[info] Continuing to Step 4 regardless — allocation step does not depend on SHAP plots.")
    if xgb_model is not None:
        probs_all = xgb_model.predict_proba(df[feature_cols])[:, 1]

# =============================================================================
# STEP 4 — CAPITAL ALLOCATION OPTIMIZER (the core USP)
# =============================================================================
step("STEP 4 — Capital allocation optimization (0/1 knapsack) vs naive baseline")

alloc_summary = None
try:
    if probs_all is None:
        raise RuntimeError("No risk scores available — Steps 2/3 must have failed.")

    df["risk_score"] = probs_all
    candidates = df[df["risk_score"] > 0.5].copy()
    candidates["expected_recovery_prob"] = np.clip(
        0.85 - 0.5*candidates["risk_score"] + 0.15*candidates["cash_flow_to_debt"].clip(lower=0), 0.05, 0.95)

    BUDGET_LAKHS = 150
    scale = 2
    cap = candidates.reset_index(drop=True)
    cap["requested_capital_lakhs"] = (cap["requested_capital_lakhs"] * scale).round() / scale
    cap["expected_value"] = cap["requested_capital_lakhs"] * cap["expected_recovery_prob"]
    weights = (cap["requested_capital_lakhs"] * scale).round().astype(int).values
    values = cap["expected_value"].values
    n, W = len(cap), int(BUDGET_LAKHS * scale)

    dp = np.zeros((n+1, W+1))
    for i in range(1, n+1):
        w_i, v_i = weights[i-1], values[i-1]
        dp[i, :] = dp[i-1, :]
        if w_i <= W:
            dp[i, w_i:] = np.maximum(dp[i-1, w_i:], dp[i-1, :W-w_i+1] + v_i)

    selected, w = [], W
    for i in range(n, 0, -1):
        if dp[i, w] != dp[i-1, w]:
            selected.append(i-1); w -= weights[i-1]
    selected = sorted(selected)
    optimized = cap.iloc[selected]
    optimized_spend, optimized_value = optimized["requested_capital_lakhs"].sum(), optimized["expected_value"].sum()

    naive_sorted = cap.sort_values("risk_score", ascending=False)
    naive_spend, naive_value, naive_selected = 0, 0, []
    for _, row in naive_sorted.iterrows():
        if naive_spend + row["requested_capital_lakhs"] <= BUDGET_LAKHS:
            naive_spend += row["requested_capital_lakhs"]; naive_value += row["expected_value"]
            naive_selected.append(row["business_id"])

    uplift = (optimized_value - naive_value) / naive_value * 100
    print(f"Candidates flagged: {len(cap)} | Budget: Rs {BUDGET_LAKHS}L")
    print(f"OPTIMIZED : {len(optimized)} funded, Rs {optimized_spend:.1f}L deployed, Rs {optimized_value:.1f}L expected value")
    print(f"NAIVE     : {len(naive_selected)} funded, Rs {naive_spend:.1f}L deployed, Rs {naive_value:.1f}L expected value")
    print(f">>> Uplift: {uplift:.1f}% more expected value recovered on the same budget <<<")

    optimized.assign(allocation_strategy="optimized")[
        ["business_id","sector","risk_score","requested_capital_lakhs","expected_recovery_prob","expected_value"]
    ].to_csv(f"{OUT}/optimized_allocation.csv", index=False)

    alloc_summary = {"budget_lakhs": BUDGET_LAKHS, "n_candidates": int(len(cap)),
        "optimized": {"n_funded": int(len(optimized)), "capital_deployed": round(float(optimized_spend),1),
                      "expected_value_recovered": round(float(optimized_value),1)},
        "naive": {"n_funded": int(len(naive_selected)), "capital_deployed": round(float(naive_spend),1),
                  "expected_value_recovered": round(float(naive_value),1)},
        "uplift_pct": round(float(uplift), 1)}
    with open(f"{OUT}/allocation_summary.json", "w") as f:
        json.dump(alloc_summary, f, indent=2)

except Exception:
    print("\n[ERROR] STEP 4 (allocation optimization) failed — full traceback below:")
    traceback.print_exc()

# =============================================================================
# STEP 5 — SELF-CONTAINED HTML REPORT (single file, images inlined where available)
# =============================================================================
step("STEP 5 — Writing self-contained HTML report")

try:
    def b64_or_none(path):
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def img_tag(path, alt):
        b = b64_or_none(path)
        if b:
            return f'<img src="data:image/png;base64,{b}" alt="{alt}">'
        return f'<p style="color:#9E3B33;">[{alt} not available — its generating step failed above]</p>'

    m = results
    rows_html = "".join(
        f'<tr><td class="{"best" if k==best_name else ""}">{k}{" (best F1)" if k==best_name else ""}</td>'
        f'<td class="num">{v["accuracy"]}</td><td class="num">{v["precision"]}</td>'
        f'<td class="num">{v["recall"]}</td><td class="num">{v["f1_score"]}</td>'
        f'<td class="num">{v["roc_auc"]}</td></tr>' for k, v in m.items()
    ) if m else '<tr><td colspan="6">No model results available — Step 2 failed.</td></tr>'

    alloc_html = ""
    if alloc_summary:
        alloc_html = f"""
        <h2>4. Capital Allocation Optimization</h2>
        <div class="grid2">
        <div><div class="metric-label">NAIVE — risk-only ranking</div>
        <div class="metric-big">₹{alloc_summary['naive']['expected_value_recovered']}L</div>
        <div class="metric-label">expected value recovered · {alloc_summary['naive']['n_funded']} businesses funded</div></div>
        <div><div class="metric-label">NEUROTRACK — optimized allocation</div>
        <div class="metric-big" style="color:var(--confirm);">₹{alloc_summary['optimized']['expected_value_recovered']}L</div>
        <div class="metric-label">expected value recovered · {alloc_summary['optimized']['n_funded']} businesses funded</div></div>
        </div>
        <div class="callout">Same ₹{alloc_summary['budget_lakhs']}L budget. <b>{alloc_summary['uplift_pct']}% more expected value recovered.</b></div>
        """
    else:
        alloc_html = "<h2>4. Capital Allocation Optimization</h2><p style='color:#9E3B33;'>Not available — Step 4 failed above.</p>"

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NeuroTrack — Model Results &amp; Allocation Analysis</title>
<style>
:root {{ --ink:#12181F; --paper:#F2F1EC; --signal:#B8742E; --steel:#5B6670; --confirm:#4C7A5E; }}
body {{ background:var(--paper); color:var(--ink); font-family:'IBM Plex Sans','Inter',system-ui,sans-serif;
        max-width:980px; margin:0 auto; padding:48px 24px 100px; line-height:1.55; }}
h1 {{ font-family:Georgia,serif; font-size:2.1rem; margin-bottom:4px; }}
h2 {{ font-family:Georgia,serif; font-size:1.35rem; margin-top:56px; border-top:1px solid #d8d5cc; padding-top:28px; }}
table {{ border-collapse:collapse; width:100%; margin:18px 0; font-size:0.92rem; }}
th, td {{ text-align:left; padding:9px 12px; border-bottom:1px solid #d8d5cc; }}
td.num, th.num {{ text-align:right; font-family:'IBM Plex Mono',monospace; }}
.best {{ color:var(--confirm); font-weight:600; }}
img {{ max-width:100%; border:1px solid #d8d5cc; margin:14px 0; }}
.callout {{ background:#fff; border-left:3px solid var(--signal); padding:16px 20px; margin:20px 0; }}
.callout b {{ color:var(--signal); }}
.grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
.metric-big {{ font-family:'IBM Plex Mono',monospace; font-size:2.1rem; color:var(--signal); }}
.metric-label {{ color:var(--steel); font-size:0.85rem; }}
</style></head><body>
<h1>NeuroTrack — Distress Prediction &amp; Capital Allocation</h1>
<h2>2. Model Comparison</h2>
<table><tr><th>Model</th><th class="num">Accuracy</th><th class="num">Precision</th><th class="num">Recall</th><th class="num">F1</th><th class="num">ROC-AUC</th></tr>
{rows_html}
</table>
{img_tag(f'{OUT}/confusion_matrices.png', 'Confusion matrices')}
{img_tag(f'{OUT}/roc_curves.png', 'ROC curves')}
<h2>3. Explainability — TreeSHAP</h2>
{img_tag(f'{OUT}/shap_summary.png', 'SHAP summary')}
{img_tag(f'{OUT}/shap_case_waterfall.png', 'SHAP case waterfall')}
{alloc_html}
</body></html>"""

    with open(f"{OUT}/neurotrack_report.html", "w") as f:
        f.write(html)
    print(f"Report written -> {OUT}/neurotrack_report.html")

except Exception:
    print("\n[ERROR] STEP 5 (report writing) failed — full traceback below:")
    traceback.print_exc()

print("\nPIPELINE FINISHED. Check the [ERROR] blocks above (if any) for anything that didn't complete.")
print(f"All outputs are in: {OUT}")
