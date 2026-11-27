import sys
import numpy as np
import pandas as pd

from app.auth import hash_password
from app.database import SessionLocal
from app.ml_service import FEATURE_COLS, compute_recovery_prob, find_dataset_path, ml_service
from app.models import Business, Prediction, User

DEMO_EMAIL = "analyst@neurotrack.demo"
DEMO_PASSWORD = "neurotrack-demo"
DEMO_NAME = "Demo Risk Analyst"


def seed(force_reseed: bool = False) -> None:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if not user:
            db.add(
                User(
                    email=DEMO_EMAIL,
                    full_name=DEMO_NAME,
                    password_hash=hash_password(DEMO_PASSWORD),
                    role="analyst",
                )
            )
            db.commit()
            print(f"Created demo user: {DEMO_EMAIL}")
        else:
            print(f"Demo user already exists: {DEMO_EMAIL}")

        existing_count = db.query(Business).count()
        if existing_count > 0 and not force_reseed:
            print(f"Businesses already seeded ({existing_count} rows); skipping dataset import.")
            return

        if existing_count > 0 and force_reseed:
            db.query(Prediction).delete()
            db.query(Business).delete()
            db.commit()
            print("Cleared existing businesses and predictions for honest re-seed.")

        dataset_path = find_dataset_path()
        df = pd.read_csv(dataset_path)
        # Honest 5-fold out-of-fold risk scores & label-free requested capital (sector + size only)
        risk_scores = ml_service.predict_oof(df)
        honest_capital = ml_service.compute_honest_requested_capital(df)

        businesses = []
        predictions = []
        for idx, row in df.iterrows():
            risk_score = float(risk_scores[idx])
            recovery_prob = compute_recovery_prob(risk_score, float(row["cash_flow_to_debt"]))
            req_cap = float(honest_capital[idx])
            expected_val = req_cap * recovery_prob

            businesses.append(
                Business(
                    business_id=str(row["business_id"]),
                    sector=str(row["sector"]),
                    current_ratio=float(row["current_ratio"]),
                    quick_ratio=float(row["quick_ratio"]),
                    debt_to_equity=float(row["debt_to_equity"]),
                    return_on_assets=float(row["return_on_assets"]),
                    net_profit_margin=float(row["net_profit_margin"]),
                    revenue_growth_3m=float(row["revenue_growth_3m"]),
                    payment_delay_days=float(row["payment_delay_days"]),
                    cash_flow_to_debt=float(row["cash_flow_to_debt"]),
                    interest_coverage_ratio=float(row["interest_coverage_ratio"]),
                    working_capital_to_assets=float(row["working_capital_to_assets"]),
                    requested_capital_lakhs=req_cap,
                    distress=int(row["distress"]),
                )
            )
            predictions.append(
                Prediction(
                    business_id=str(row["business_id"]),
                    risk_score=risk_score,
                    expected_recovery_prob=recovery_prob,
                    expected_value=float(np.round(expected_val, 4)),
                    model_name="XGBoost",
                )
            )

        db.bulk_save_objects(businesses)
        db.flush()
        db.bulk_save_objects(predictions)
        db.commit()
        print(f"Seeded {len(businesses)} businesses and predictions from {dataset_path.name}.")
    finally:
        db.close()


if __name__ == "__main__":
    seed(force_reseed="--reseed" in sys.argv)
