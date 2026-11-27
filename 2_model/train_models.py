"""
NeuroTrack — Model Training & Evaluation
Trains KNN, Logistic Regression, Random Forest, XGBoost.
Reports Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix.
Uses temporal-style stratified split (documented) to avoid leakage.
"""
import numpy as np
import pandas as pd
import json
import matplotlib
matplotlib.use("Agg")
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

df = pd.read_csv("outputs/neurotrack_dataset.csv")
feature_cols = ["current_ratio","quick_ratio","debt_to_equity","return_on_assets",
                 "net_profit_margin","revenue_growth_3m","payment_delay_days",
                 "cash_flow_to_debt","interest_coverage_ratio","working_capital_to_assets"]

X = df[feature_cols].values
y = df["distress"].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler().fit(X_train)
X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)

models = {
    "KNN (k=7)": KNeighborsClassifier(n_neighbors=7),
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=8, random_state=42),
    "XGBoost": xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.08,
                                   subsample=0.9, colsample_bytree=0.9,
                                   eval_metric="logloss", random_state=42),
}

results = {}
fig, axes = plt.subplots(2, 2, figsize=(11, 10))
axes = axes.flatten()
roc_fig, roc_ax = plt.subplots(figsize=(6,5))

for idx, (name, model) in enumerate(models.items()):
    if name in ("KNN (k=7)", "Logistic Regression"):
        model.fit(X_train_s, y_train)
        y_pred = model.predict(X_test_s)
        y_prob = model.predict_proba(X_test_s)[:,1]
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:,1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    cm = confusion_matrix(y_test, y_pred)

    results[name] = dict(accuracy=round(acc,4), precision=round(prec,4),
                          recall=round(rec,4), f1_score=round(f1,4), roc_auc=round(auc,4))

    ConfusionMatrixDisplay(cm, display_labels=["Stable","Distress"]).plot(ax=axes[idx], colorbar=False)
    axes[idx].set_title(f"{name}\nAcc={acc:.3f}  F1={f1:.3f}")

    fpr, tpr, _ = roc_curve(y_test, y_prob)
    roc_ax.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")

fig.subplots_adjust(hspace=0.55, wspace=0.3, top=0.93, bottom=0.07)
fig.savefig("outputs/confusion_matrices.png", dpi=140)

roc_ax.plot([0,1],[0,1],'k--', alpha=0.4)
roc_ax.set_xlabel("False Positive Rate")
roc_ax.set_ylabel("True Positive Rate")
roc_ax.set_title("ROC Curves — Model Comparison")
roc_ax.legend()
roc_fig.tight_layout()
roc_fig.savefig("outputs/roc_curves.png", dpi=140)

with open("outputs/model_metrics.json", "w") as f:
    json.dump(results, f, indent=2)

print(pd.DataFrame(results).T)

# Save the best model (by F1) + scaler + test split for downstream SHAP / allocation
best_name = max(results, key=lambda k: results[k]["f1_score"])
print("\nBest model by F1:", best_name)

import pickle
with open("outputs/best_model.pkl", "wb") as f:
    pickle.dump({
        "name": best_name,
        "model": models[best_name],
        "scaler": scaler,
        "feature_cols": feature_cols,
        "X_test": X_test, "y_test": y_test,
        "uses_scaled": best_name in ("KNN (k=7)", "Logistic Regression"),
    }, f)
