import pandas as pd, numpy as np, joblib, shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

xgb_model = joblib.load("xgb_model.joblib")
X_test = pd.read_csv("X_test.csv")

explainer = shap.TreeExplainer(xgb_model)
shap_values = explainer.shap_values(X_test)

# Global feature importance (mean |SHAP|)
mean_abs_shap = np.abs(shap_values).mean(axis=0)
importance = pd.DataFrame({"feature": X_test.columns, "mean_abs_shap": mean_abs_shap}).sort_values("mean_abs_shap", ascending=False)
importance.to_csv("shap_feature_importance.csv", index=False)
print(importance.to_string(index=False))

plt.figure(figsize=(7,4.5))
shap.summary_plot(shap_values, X_test, show=False, plot_type="bar")
plt.tight_layout()
plt.savefig("shap_summary_bar.png", dpi=150)
plt.close()

plt.figure(figsize=(7,4.5))
shap.summary_plot(shap_values, X_test, show=False)
plt.tight_layout()
plt.savefig("shap_summary_beeswarm.png", dpi=150)
plt.close()

# Save per-row SHAP values for the test set (for per-case "diagnosis" in the app)
shap_df = pd.DataFrame(shap_values, columns=[f"shap_{c}" for c in X_test.columns])
shap_df.to_csv("shap_values_test.csv", index=False)
print("\nSaved SHAP outputs.")
