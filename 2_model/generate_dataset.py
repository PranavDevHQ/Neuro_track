"""
NeuroTrack — Synthetic SME Financial Distress Dataset Generator
Produces a text-readable CSV of businesses with financial ratios,
a binary distress label, and metadata used later for the
capital-allocation optimization layer (requested capital, sector).
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N = 8000  # demo-scale; pipeline is designed to scale to much larger real data
sectors = ["Manufacturing", "Retail", "Logistics", "Textiles", "F&B", "Construction"]

rows = []
for i in range(N):
    sector = np.random.choice(sectors)
    # base "health" latent variable drives correlated features
    health = np.random.normal(0, 1)

    current_ratio       = np.clip(1.5 + 0.5*health + np.random.normal(0, 0.3), 0.2, 4.0)
    quick_ratio          = np.clip(current_ratio - np.random.uniform(0.2, 0.6), 0.1, 3.5)
    debt_to_equity        = np.clip(1.2 - 0.4*health + np.random.normal(0, 0.4), 0.05, 5.0)
    return_on_assets       = np.clip(0.05 + 0.04*health + np.random.normal(0, 0.03), -0.3, 0.35)
    net_profit_margin        = np.clip(0.06 + 0.05*health + np.random.normal(0, 0.04), -0.4, 0.4)
    revenue_growth_3m          = np.clip(0.02 + 0.06*health + np.random.normal(0, 0.05), -0.6, 0.6)
    payment_delay_days            = np.clip(15 - 8*health + np.random.normal(0, 6), 0, 90)
    cash_flow_to_debt               = np.clip(0.3 + 0.25*health + np.random.normal(0, 0.15), -0.6, 1.2)
    interest_coverage_ratio           = np.clip(4 + 2.5*health + np.random.normal(0, 1.5), -2, 15)
    working_capital_to_assets           = np.clip(0.2 + 0.15*health + np.random.normal(0, 0.1), -0.4, 0.6)

    # latent distress score (lower health -> higher distress probability)
    distress_logit = (-2.2*health + 0.02*payment_delay_days - 3*cash_flow_to_debt
                       - 1.5*current_ratio*0.3 + np.random.normal(0, 0.8))
    distress_prob = 1 / (1 + np.exp(-distress_logit))
    distress_label = int(distress_prob > np.random.uniform(0.35, 0.55))

    requested_capital_lakhs = round(np.clip(np.random.uniform(2, 25) * (1.3 if distress_label else 0.4), 1, 40), 1)

    rows.append(dict(
        business_id=f"BIZ{i:05d}",
        sector=sector,
        current_ratio=round(current_ratio, 2),
        quick_ratio=round(quick_ratio, 2),
        debt_to_equity=round(debt_to_equity, 2),
        return_on_assets=round(return_on_assets, 3),
        net_profit_margin=round(net_profit_margin, 3),
        revenue_growth_3m=round(revenue_growth_3m, 3),
        payment_delay_days=round(payment_delay_days, 1),
        cash_flow_to_debt=round(cash_flow_to_debt, 3),
        interest_coverage_ratio=round(interest_coverage_ratio, 2),
        working_capital_to_assets=round(working_capital_to_assets, 3),
        requested_capital_lakhs=requested_capital_lakhs,
        distress=distress_label,
    ))

df = pd.DataFrame(rows)
df.to_csv("outputs/neurotrack_dataset.csv", index=False)
print("Saved", len(df), "rows to outputs/neurotrack_dataset.csv")
print(df["distress"].value_counts(normalize=True))
