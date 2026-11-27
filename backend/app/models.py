from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(64), nullable=False, default="analyst")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(String(32), unique=True, nullable=False, index=True)
    sector = Column(String(64), nullable=False, index=True)
    current_ratio = Column(Float, nullable=False)
    quick_ratio = Column(Float, nullable=False)
    debt_to_equity = Column(Float, nullable=False)
    return_on_assets = Column(Float, nullable=False)
    net_profit_margin = Column(Float, nullable=False)
    revenue_growth_3m = Column(Float, nullable=False)
    payment_delay_days = Column(Float, nullable=False)
    cash_flow_to_debt = Column(Float, nullable=False)
    interest_coverage_ratio = Column(Float, nullable=False)
    working_capital_to_assets = Column(Float, nullable=False)
    requested_capital_lakhs = Column(Float, nullable=False)
    distress = Column(Integer, nullable=False)

    prediction = relationship("Prediction", back_populates="business", uselist=False)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(
        String(32),
        ForeignKey("businesses.business_id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    risk_score = Column(Float, nullable=False, index=True)
    expected_recovery_prob = Column(Float, nullable=False)
    expected_value = Column(Float, nullable=False)
    model_name = Column(String(64), nullable=False, default="XGBoost")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    business = relationship("Business", back_populates="prediction")


class Allocation(Base):
    __tablename__ = "allocations"

    id = Column(Integer, primary_key=True, index=True)
    budget_lakhs = Column(Float, nullable=False)
    n_candidates = Column(Integer, nullable=False)
    baseline_n_funded = Column(Integer, nullable=False)
    baseline_spend = Column(Float, nullable=False)
    baseline_expected_value = Column(Float, nullable=False)
    baseline_businesses_json = Column(Text, nullable=False)
    optimizer_n_funded = Column(Integer, nullable=False)
    optimizer_spend = Column(Float, nullable=False)
    optimizer_expected_value = Column(Float, nullable=False)
    optimizer_businesses_json = Column(Text, nullable=False)
    uplift_pct = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    decisions = relationship("Decision", back_populates="allocation")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    allocation_id = Column(
        Integer,
        ForeignKey("allocations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recommended_action = Column(String(64), nullable=False, default="Approve Optimizer")
    decision = Column(String(64), nullable=False)
    reason = Column(Text, nullable=False)
    decided_by = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    allocation = relationship("Allocation", back_populates="decisions")
