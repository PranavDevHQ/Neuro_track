import numpy as np
import pandas as pd

np.random.seed(42)

N_BUSINESSES = 6000
SECTORS = ["Manufacturing", "Retail", "Logistics", "Textiles", "Food Processing", "Construction"]
MONTHS = 12

rows = []
for biz_id in range(1, N_BUSINESSES + 1):
    sector = np.random.choice(SECTORS)
    base_revenue = np.random.lognormal(mean=13.5, sigma=0.6)   # base monthly revenue in INR
    base_cashflow = base_revenue * np.random.uniform(0.05, 0.25)
    base_delay = np.random.uniform(2, 10)                       # baseline payment delay days
    debt_ratio = np.clip(np.random.normal(0.45, 0.18), 0.05, 1.3)
    liquidity_ratio = np.clip(np.random.normal(1.3, 0.5), 0.2, 3.5)

    # latent distress propensity drives a downward drift in revenue/cashflow and upward drift in delay
    distress_propensity = (
        0.9 * debt_ratio
        - 0.7 * liquidity_ratio
        + np.random.normal(0, 0.4)
    )
    monthly_drift = -0.015 * distress_propensity  # negative drift if propensity high

    revenue_series, cashflow_series, delay_series = [], [], []
    rev, cf, delay = base_revenue, base_cashflow, base_delay
    for m in range(MONTHS):
        rev = max(rev * (1 + monthly_drift + np.random.normal(0, 0.04)), base_revenue * 0.1)
        cf = max(cf * (1 + monthly_drift * 1.3 + np.random.normal(0, 0.06)), 0)
        delay = max(delay * (1 + 0.02 * distress_propensity + np.random.normal(0, 0.05)), 0)
        revenue_series.append(rev)
        cashflow_series.append(cf)
        delay_series.append(delay)

    # engineered trend features (3-month slope, normalized)
    rev_arr, cf_arr, delay_arr = np.array(revenue_series), np.array(cashflow_series), np.array(delay_series)
    rev_trend_3m = (rev_arr[-1] - rev_arr[-4]) / (abs(rev_arr[-4]) + 1e-6)
    cf_trend_3m = (cf_arr[-1] - cf_arr[-4]) / (abs(cf_arr[-4]) + 1e-6)
    delay_trend_3m = (delay_arr[-1] - delay_arr[-4]) / (abs(delay_arr[-4]) + 1e-6)
    rev_volatility = np.std(np.diff(rev_arr) / (rev_arr[:-1] + 1e-6))

    # future distress label: logistic function of latent propensity + realized trends (adds real signal + noise)
    z = (
        1.6 * distress_propensity
        - 3.0 * rev_trend_3m
        - 2.0 * cf_trend_3m
        + 1.8 * delay_trend_3m
        + 0.8 * (debt_ratio - 0.45)
        - 0.6 * (liquidity_ratio - 1.3)
        + np.random.normal(0, 0.6)
    )
    prob_distress = 1 / (1 + np.exp(-z))
    future_distress = np.random.binomial(1, prob_distress)

    rows.append({
        "business_id": f"BIZ{biz_id:05d}",
        "sector": sector,
        "revenue_last": rev_arr[-1],
        "cashflow_last": cf_arr[-1],
        "payment_delay_last": delay_arr[-1],
        "revenue_trend_3m": rev_trend_3m,
        "cashflow_trend_3m": cf_trend_3m,
        "payment_delay_trend_3m": delay_trend_3m,
        "revenue_volatility": rev_volatility,
        "debt_ratio": debt_ratio,
        "liquidity_ratio": liquidity_ratio,
        "future_distress": future_distress,
        "true_prob_distress": prob_distress,          # latent ground-truth prob (kept for reference/eval only)
        "revenue_history": ";".join(f"{v:.1f}" for v in rev_arr),
        "cashflow_history": ";".join(f"{v:.1f}" for v in cf_arr),
        "payment_delay_history": ";".join(f"{v:.1f}" for v in delay_arr),
    })

df = pd.DataFrame(rows)
df.to_csv("neurotrack_dataset.csv", index=False)
print(df.shape)
print(df["future_distress"].value_counts(normalize=True))
print(df.head(3).to_string())
