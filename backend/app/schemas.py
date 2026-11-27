from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    email: str
    full_name: str
    role: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class BusinessSummaryOut(BaseModel):
    business_id: str
    sector: str
    requested_capital: float
    risk_score: float
    expected_recovery_prob: float
    expected_value: float
    distress: int
    status: str


class DriverOut(BaseModel):
    feature: str
    label: str
    value: float
    feature_value: float


class ExplainResponse(BaseModel):
    business_id: str
    sector: str
    requested_capital: float
    risk_score: float
    expected_recovery_prob: float
    status: str
    features: Dict[str, float]
    drivers: List[DriverOut]


class WhatIfRequest(BaseModel):
    business_id: str
    features: Dict[str, float]


class WhatIfResponse(BaseModel):
    business_id: str
    risk_score: float
    expected_recovery_prob: float
    status: str
    drivers: List[DriverOut]


class AllocateRequest(BaseModel):
    budget: float = Field(..., description="Rescue budget in lakhs INR")
    false_rescue_cost: float = Field(default=1.0, ge=0.5, le=3.0)
    missed_rescue_cost: float = Field(default=1.0, ge=0.5, le=3.0)


class CounterfactualRequest(BaseModel):
    budget: float = Field(default=150.0, gt=0, le=5000)
    false_rescue_cost: float = Field(default=1.0, ge=0.5, le=3.0)
    missed_rescue_cost: float = Field(default=1.0, ge=0.5, le=3.0)


class CounterfactualResponse(BaseModel):
    business_id: str
    budget_lakhs: float
    currently_funded: bool
    is_candidate: bool
    budget_counterfactual: str
    feature_counterfactual: str
    n_funded: int
    optimizer_expected_value: float
    funded_sample: List[str]


class SentinelDriverMoveOut(BaseModel):
    feature: str
    label: str
    delta_shap: float
    current_shap: float


class SentinelItemOut(BaseModel):
    business_id: str
    sector: str
    risk_score: float
    prev_risk_score: float
    risk_delta: float
    status: str
    top_moved_drivers: List[SentinelDriverMoveOut]


class SentinelResponse(BaseModel):
    quarter: str
    quarters: List[str]
    alerts: List[SentinelItemOut]
    items: List[SentinelItemOut]


class FundedBusinessOut(BaseModel):
    business_id: str
    sector: str
    risk_score: float
    requested_capital: float
    expected_recovery_prob: float
    expected_value: float


class StrategyResultOut(BaseModel):
    n_funded: int
    capital_deployed: float
    capital_used: float
    expected_value: float
    efficiency_pct: float
    businesses: List[FundedBusinessOut]


class AllocationDiffItemOut(BaseModel):
    business_id: str
    sector: str
    risk_score: float
    requested_capital: float
    expected_recovery_prob: float
    expected_value: float
    reason: str


class AllocateResponse(BaseModel):
    allocation_id: int
    budget_lakhs: float
    n_candidates: int
    uplift_pct: float
    baseline: StrategyResultOut
    optimizer: StrategyResultOut
    skipped_by_optimizer: List[AllocationDiffItemOut] = []
    picked_by_optimizer: List[AllocationDiffItemOut] = []


class DecisionCreateRequest(BaseModel):
    allocation_id: int
    recommended_action: str = Field(default="Approve Optimizer", min_length=1, max_length=64)
    decision: str = Field(..., min_length=1, max_length=64)
    reason: str = Field(..., min_length=1, max_length=2000)


class DecisionOut(BaseModel):
    id: int
    allocation_id: int
    recommended_action: str = "Approve Optimizer"
    decision: str
    reason: str
    decided_by: str
    created_at: datetime
    budget_lakhs: Optional[float] = None
    baseline_expected_value: Optional[float] = None
    optimizer_expected_value: Optional[float] = None
    optimizer_n_funded: Optional[int] = None


class OverrideReasonCountOut(BaseModel):
    reason: str
    count: int


class DecisionSummaryOut(BaseModel):
    total_decisions: int
    override_count: int
    override_rate_pct: float
    top_override_reasons: List[OverrideReasonCountOut]
