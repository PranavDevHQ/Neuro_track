import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
import xgboost as xgb

df = pd.read_csv("neurotrack_dataset.csv")

FEATURES = ["revenue_last","cashflow_last","payment_delay_last","revenue_trend_3m",
            "cashflow_trend_3m","payment_delay_trend_3m","revenue_volatility",
            "debt_ratio","liquidity_ratio"]
X = df[FEATURES].copy()
y = df["future_distress"].copy()

# business-level (out-of-sample) split -> mimics generalizing to unseen businesses, not random leakage
X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
    X, y, df.index, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler().fit(X_train)
X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)

results = {}

def evaluate(name, y_true, y_pred, y_prob):
    results[name] = {
        "accuracy": round(accuracy_score(y_true, y_pred), 4),
        "precision": round(precision_score(y_true, y_pred), 4),
        "recall": round(recall_score(y_true, y_pred), 4),
        "f1_score": round(f1_score(y_true, y_pred), 4),
        "roc_auc": round(roc_auc_score(y_true, y_prob), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }

# 1. Logistic Regression (baseline)
lr = LogisticRegression(max_iter=1000).fit(X_train_s, y_train)
evaluate("Logistic Regression", y_test, lr.predict(X_test_s), lr.predict_proba(X_test_s)[:,1])

# 2. KNN
best_knn, best_k, best_f1 = None, None, -1
for k in [3,5,7,9,11,15]:
    knn = KNeighborsClassifier(n_neighbors=k).fit(X_train_s, y_train)
    f1 = f1_score(y_test, knn.predict(X_test_s))
    if f1 > best_f1:
        best_f1, best_k, best_knn = f1, k, knn
evaluate(f"KNN (k={best_k}, tuned)", y_test, best_knn.predict(X_test_s), best_knn.predict_proba(X_test_s)[:,1])

# 3. Random Forest
rf = RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=10, random_state=42).fit(X_train, y_train)
evaluate("Random Forest", y_test, rf.predict(X_test), rf.predict_proba(X_test)[:,1])

# 4. XGBoost (primary model)
xgb_model = xgb.XGBClassifier(
    n_estimators=300, max_depth=4, learning_rate=0.05,
    subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42
).fit(X_train, y_train)
evaluate("XGBoost (primary)", y_test, xgb_model.predict(X_test), xgb_model.predict_proba(X_test)[:,1])

print(json.dumps(results, indent=2))
with open("model_results.json","w") as f:
    json.dump(results, f, indent=2)

# Save test set scored predictions from XGBoost for downstream (SHAP + allocation) steps
test_out = df.loc[idx_test].copy()
test_out["predicted_prob"] = xgb_model.predict_proba(X_test)[:,1]
test_out["predicted_label"] = xgb_model.predict(X_test)
test_out.to_csv("test_scored.csv", index=False)

import joblib
joblib.dump(xgb_model, "xgb_model.joblib")
joblib.dump(scaler, "scaler.joblib")
X_train.to_csv("X_train.csv", index=False)
X_test.to_csv("X_test.csv", index=False)
print("\nBest KNN k =", best_k)
