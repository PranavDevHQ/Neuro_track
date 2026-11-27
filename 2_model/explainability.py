"""
NeuroTrack — Explainability Layer (TreeSHAP on XGBoost)
Matches the stated methodology: tree-based model + SHAP for
per-case diagnosis. Produces global feature importance + a
per-case waterfall-style explanation for one sample "critical" case.
"""
import pandas as pd
import numpy as np
import xgboost as xgb
import shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv("outputs/neurotrack_dataset.csv")
feature_cols = ["current_ratio","quick_ratio","debt_to_equity","return_on_assets",
                 "net_profit_margin","revenue_growth_3m","payment_delay_days",
                 "cash_flow_to_debt","interest_coverage_ratio","working_capital_to_assets"]
X = df[feature_cols]
y = df["distress"]

model = xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.08,
                            subsample=0.9, colsample_bytree=0.9,
                            eval_metric="logloss", random_state=42)
model.fit(X, y)

explainer = shap.TreeExplainer(model)
shap_values = explainer(X)

# Global summary plot
plt.figure()
shap.summary_plot(shap_values, X, show=False, plot_size=(8,6))
plt.tight_layout()
plt.savefig("outputs/shap_summary.png", dpi=140, bbox_inches="tight")
plt.close()

# Per-case explanation: pick the highest-risk business as the demo case
probs = model.predict_proba(X)[:,1]
case_idx = int(np.argmax(probs))
case_id = df.iloc[case_idx]["business_id"]

plt.figure()
shap.plots.waterfall(shap_values[case_idx], show=False, max_display=8)
plt.tight_layout()
plt.savefig("outputs/shap_case_waterfall.png", dpi=140, bbox_inches="tight")
plt.close()

print(f"Demo case: {case_id}  predicted risk = {probs[case_idx]:.3f}")

# Save top global drivers as a small table for the report
mean_abs_shap = np.abs(shap_values.values).mean(axis=0)
importance = pd.Series(mean_abs_shap, index=feature_cols).sort_values(ascending=False)
importance.to_csv("outputs/shap_global_importance.csv", header=["mean_abs_shap"])
print(importance)
