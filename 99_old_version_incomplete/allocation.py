import pandas as pd, numpy as np, json

np.random.seed(7)
df = pd.read_csv("test_scored.csv")

# Only consider businesses the model flagged as meaningfully at risk
candidates = df[df["predicted_prob"] >= 0.35].copy().reset_index(drop=True)

# Reachability: how open the recovery window still is (higher liquidity & lower debt -> more reachable)
candidates["reachability"] = (
    0.55 * (candidates["liquidity_ratio"] / candidates["liquidity_ratio"].max())
    + 0.45 * (1 - candidates["debt_ratio"] / candidates["debt_ratio"].max())
) * 100
candidates["reachability"] = candidates["reachability"].clip(5, 98).round(1)

# Requested capital: scaled to business size (proxied by revenue), capped to realistic SME ticket sizes
candidates["requested_capital"] = (candidates["revenue_last"] * np.random.uniform(0.08, 0.22, len(candidates))).round(0)
candidates["requested_capital"] = candidates["requested_capital"].clip(50000, 2500000)

# Recovery probability if funded = base recovery likelihood driven by reachability + model confidence, dampened by risk
candidates["recovery_probability"] = np.clip(
    (candidates["reachability"] / 100) * 0.75 + (1 - candidates["predicted_prob"]) * 0.25,
    0.03, 0.95
).round(3)

candidates["expected_value_recovered"] = (candidates["requested_capital"] * candidates["recovery_probability"]).round(0)
candidates["value_density"] = (candidates["expected_value_recovered"] / candidates["requested_capital"]).round(4)  # = recovery_probability

# Conviction level pivot: based on how far predicted_prob is from the decision boundary (0.5) + reachability confidence
def conviction(row):
    margin = abs(row["predicted_prob"] - 0.5)
    if margin > 0.2 and row["reachability"] > 40:
        return "High"
    elif margin > 0.08:
        return "Moderate"
    return "Low"
candidates["conviction"] = candidates.apply(conviction, axis=1)

TOTAL_BUDGET = 5_00_00_000  # Rs 5 crore rescue fund, illustrative

# --- Naive allocation: fund strictly by highest risk first (what most prediction-only models would do) ---
naive_sorted = candidates.sort_values("predicted_prob", ascending=False).reset_index(drop=True)
naive_alloc, spent = [], 0
for _, row in naive_sorted.iterrows():
    if spent + row["requested_capital"] <= TOTAL_BUDGET:
        naive_alloc.append(row)
        spent += row["requested_capital"]
naive_df = pd.DataFrame(naive_alloc)
naive_ev = naive_df["expected_value_recovered"].sum()
naive_spent = naive_df["requested_capital"].sum()
naive_n = len(naive_df)

# --- Optimized allocation: greedy by expected-value density (fractional-knapsack style), budget constrained ---
opt_sorted = candidates.sort_values("value_density", ascending=False).reset_index(drop=True)
opt_alloc, spent2 = [], 0
for _, row in opt_sorted.iterrows():
    if spent2 + row["requested_capital"] <= TOTAL_BUDGET:
        opt_alloc.append(row)
        spent2 += row["requested_capital"]
opt_df = pd.DataFrame(opt_alloc)
opt_ev = opt_df["expected_value_recovered"].sum()
opt_spent = opt_df["requested_capital"].sum()
opt_n = len(opt_df)

summary = {
    "total_budget": TOTAL_BUDGET,
    "candidates_considered": len(candidates),
    "naive_risk_ranked": {
        "businesses_funded": int(naive_n),
        "capital_deployed": float(naive_spent),
        "expected_value_recovered": float(naive_ev),
        "recovery_efficiency_pct": round(float(naive_ev) / float(naive_spent) * 100, 2) if naive_spent else 0,
    },
    "optimized_allocation": {
        "businesses_funded": int(opt_n),
        "capital_deployed": float(opt_spent),
        "expected_value_recovered": float(opt_ev),
        "recovery_efficiency_pct": round(float(opt_ev) / float(opt_spent) * 100, 2) if opt_spent else 0,
    },
    "improvement": {
        "additional_expected_value_recovered": float(opt_ev - naive_ev),
        "pct_improvement": round((float(opt_ev) - float(naive_ev)) / float(naive_ev) * 100, 2) if naive_ev else 0,
        "additional_businesses_saved": int(opt_n - naive_n),
    }
}
print(json.dumps(summary, indent=2))
with open("allocation_summary.json","w") as f:
    json.dump(summary, f, indent=2)

candidates.to_csv("allocation_candidates.csv", index=False)
opt_df.to_csv("optimized_allocation.csv", index=False)
naive_df.to_csv("naive_allocation.csv", index=False)
