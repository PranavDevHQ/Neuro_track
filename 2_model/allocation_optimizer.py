"""
NeuroTrack — Capital Allocation Optimizer (the core USP)
Given a fixed rescue budget, selects which flagged businesses to
fund to MAXIMIZE total expected recovered value, using a 0/1
knapsack (dynamic programming) over:
  value_i  = requested_capital_i * expected_recovery_probability_i
  weight_i = requested_capital_i
  budget   = fixed rescue fund

Also computes the NAIVE baseline (fund purely by highest risk
score first) so the two can be compared head-to-head — this
comparison IS the headline demo moment.
"""
import pandas as pd
import numpy as np
import xgboost as xgb

df = pd.read_csv("outputs/neurotrack_dataset.csv")
feature_cols = ["current_ratio","quick_ratio","debt_to_equity","return_on_assets",
                 "net_profit_margin","revenue_growth_3m","payment_delay_days",
                 "cash_flow_to_debt","interest_coverage_ratio","working_capital_to_assets"]

model = xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.08,
                            subsample=0.9, colsample_bytree=0.9,
                            eval_metric="logloss", random_state=42)
model.fit(df[feature_cols], df["distress"])
df["risk_score"] = model.predict_proba(df[feature_cols])[:, 1]

# Only "flagged" (distressed / at-risk) businesses are candidates for funding
candidates = df[df["risk_score"] > 0.5].copy()

# Reachability proxy: recovery probability is higher when risk is not maxed out
# and financial cushion (current_ratio, cash_flow_to_debt) is still positive.
candidates["expected_recovery_prob"] = np.clip(
    0.85 - 0.5*candidates["risk_score"] + 0.15*candidates["cash_flow_to_debt"].clip(lower=0),
    0.05, 0.95
)
candidates["expected_value"] = candidates["requested_capital_lakhs"] * candidates["expected_recovery_prob"]

BUDGET_LAKHS = 150  # fixed rescue fund for the demo, in lakhs INR

# ---- 0/1 Knapsack via dynamic programming (capital rounded to nearest 0.5L for tractable DP) ----
scale = 2  # 0.5L resolution
cap = candidates.reset_index(drop=True)
# Round requested capital itself to the 0.5L grid so weight and value stay consistent
# (prevents the summed true capital from ever exceeding the stated budget)
cap["requested_capital_lakhs"] = (cap["requested_capital_lakhs"] * scale).round() / scale
cap["expected_value"] = cap["requested_capital_lakhs"] * cap["expected_recovery_prob"]
weights = (cap["requested_capital_lakhs"] * scale).round().astype(int).values
values = cap["expected_value"].values
n = len(cap)
W = int(BUDGET_LAKHS * scale)

dp = np.zeros((n+1, W+1))
for i in range(1, n+1):
    w_i, v_i = weights[i-1], values[i-1]
    dp[i, :] = dp[i-1, :]
    if w_i <= W:
        dp[i, w_i:] = np.maximum(dp[i-1, w_i:], dp[i-1, :W-w_i+1] + v_i)

# Backtrack to find selected businesses
selected = []
w = W
for i in range(n, 0, -1):
    if dp[i, w] != dp[i-1, w]:
        selected.append(i-1)
        w -= weights[i-1]
selected = sorted(selected)

optimized = cap.iloc[selected]
optimized_spend = optimized["requested_capital_lakhs"].sum()
optimized_value = optimized["expected_value"].sum()

# ---- Naive baseline: fund highest risk_score first until budget exhausted ----
naive_sorted = cap.sort_values("risk_score", ascending=False)
naive_spend, naive_value, naive_selected = 0, 0, []
for _, row in naive_sorted.iterrows():
    if naive_spend + row["requested_capital_lakhs"] <= BUDGET_LAKHS:
        naive_spend += row["requested_capital_lakhs"]
        naive_value += row["expected_value"]
        naive_selected.append(row["business_id"])

print(f"Candidates (flagged businesses): {len(cap)}")
print(f"Budget: Rs {BUDGET_LAKHS} lakhs\n")

print("=== OPTIMIZED ALLOCATION (NeuroTrack) ===")
print(f"Businesses funded: {len(optimized)}")
print(f"Capital deployed:  Rs {optimized_spend:.1f}L")
print(f"Expected value recovered: Rs {optimized_value:.1f}L")
print(f"Recovery efficiency: {optimized_value/optimized_spend*100:.1f}% of deployed capital\n")

print("=== NAIVE RISK-ONLY ALLOCATION (baseline) ===")
print(f"Businesses funded: {len(naive_selected)}")
print(f"Capital deployed:  Rs {naive_spend:.1f}L")
print(f"Expected value recovered: Rs {naive_value:.1f}L")
print(f"Recovery efficiency: {naive_value/naive_spend*100:.1f}% of deployed capital\n")

uplift = (optimized_value - naive_value) / naive_value * 100
print(f">>> Optimization uplift over naive risk-ranking: {uplift:.1f}% more expected value recovered, same budget <<<")

optimized.assign(allocation_strategy="optimized")[
    ["business_id","sector","risk_score","requested_capital_lakhs","expected_recovery_prob","expected_value"]
].to_csv("outputs/optimized_allocation.csv", index=False)

summary = {
    "budget_lakhs": BUDGET_LAKHS,
    "n_candidates": int(len(cap)),
    "optimized": {"n_funded": int(len(optimized)), "capital_deployed": round(float(optimized_spend),1),
                  "expected_value_recovered": round(float(optimized_value),1)},
    "naive": {"n_funded": int(len(naive_selected)), "capital_deployed": round(float(naive_spend),1),
              "expected_value_recovered": round(float(naive_value),1)},
    "uplift_pct": round(float(uplift), 1),
}
import json
with open("outputs/allocation_summary.json","w") as f:
    json.dump(summary, f, indent=2)
