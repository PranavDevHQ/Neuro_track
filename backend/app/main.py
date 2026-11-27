import json
from typing import List, Optional

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import asc, desc, text
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, verify_password
from app.config import settings
from app.database import get_db
from app.ml_service import FEATURE_COLS, load_model_metrics, ml_service, risk_status
from app.models import Allocation, Business, Decision, Prediction, User
from app.schemas import (
    AllocateRequest,
    AllocateResponse,
    BusinessSummaryOut,
    CounterfactualRequest,
    CounterfactualResponse,
    DecisionCreateRequest,
    DecisionOut,
    DecisionSummaryOut,
    ExplainResponse,
    LoginRequest,
    LoginResponse,
    SentinelResponse,
    UserOut,
    WhatIfRequest,
    WhatIfResponse,
)

app = FastAPI(
    title="NeuroTrack API",
    description="Explainable early-warning and capital-allocation decision support for SME financial distress.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}


@app.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.strip().lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(email=user.email, role=user.role, full_name=user.full_name)
    return LoginResponse(
        access_token=token,
        user=UserOut(email=user.email, full_name=user.full_name, role=user.role),
    )


@app.get("/businesses", response_model=List[BusinessSummaryOut])
def list_businesses(
    sector: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    sort_by: str = Query(default="risk_score"),
    sort_dir: str = Query(default="desc"),
    limit: int = Query(default=500, ge=1, le=8000),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Business, Prediction).join(
        Prediction, Business.business_id == Prediction.business_id
    )

    if sector and sector.lower() != "all":
        query = query.filter(Business.sector == sector)
    if search:
        query = query.filter(Business.business_id.ilike(f"%{search.strip()}%"))
    if status_filter:
        s = status_filter.lower()
        if s == "critical":
            query = query.filter(Prediction.risk_score >= 0.7)
        elif s == "watch":
            query = query.filter(Prediction.risk_score >= 0.4, Prediction.risk_score < 0.7)
        elif s == "stable":
            query = query.filter(Prediction.risk_score < 0.4)

    sort_map = {
        "business_id": Business.business_id,
        "sector": Business.sector,
        "requested_capital": Business.requested_capital_lakhs,
        "risk_score": Prediction.risk_score,
        "expected_recovery_prob": Prediction.expected_recovery_prob,
        "expected_value": Prediction.expected_value,
    }
    sort_col = sort_map.get(sort_by, Prediction.risk_score)
    order_fn = asc if sort_dir.lower() == "asc" else desc

    rows = query.order_by(order_fn(sort_col)).offset(offset).limit(limit).all()
    return [
        BusinessSummaryOut(
            business_id=b.business_id,
            sector=b.sector,
            requested_capital=round(float(b.requested_capital_lakhs), 1),
            risk_score=round(float(p.risk_score), 4),
            expected_recovery_prob=round(float(p.expected_recovery_prob), 4),
            expected_value=round(float(p.expected_value), 2),
            distress=int(b.distress),
            status=risk_status(float(p.risk_score)),
        )
        for b, p in rows
    ]


@app.get("/businesses/{business_id}/explain", response_model=ExplainResponse)
def explain_business(
    business_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = db.query(Business).filter(Business.business_id == business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")

    features = {col: float(getattr(biz, col)) for col in FEATURE_COLS}
    risk_score, recovery_prob, drivers = ml_service.predict_and_explain_one(features)

    return ExplainResponse(
        business_id=biz.business_id,
        sector=biz.sector,
        requested_capital=round(float(biz.requested_capital_lakhs), 1),
        risk_score=round(risk_score, 4),
        expected_recovery_prob=round(recovery_prob, 4),
        status=risk_status(risk_score),
        features=features,
        drivers=drivers,
    )


@app.post("/whatif", response_model=WhatIfResponse)
def whatif_simulation(
    payload: WhatIfRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = db.query(Business).filter(Business.business_id == payload.business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")

    merged_features = {col: float(getattr(biz, col)) for col in FEATURE_COLS}
    for col in FEATURE_COLS:
        if col in payload.features:
            merged_features[col] = float(payload.features[col])

    risk_score, recovery_prob, drivers = ml_service.predict_and_explain_one(merged_features)
    return WhatIfResponse(
        business_id=biz.business_id,
        risk_score=round(risk_score, 4),
        expected_recovery_prob=round(recovery_prob, 4),
        status=risk_status(risk_score),
        drivers=drivers,
    )


@app.post("/allocate", response_model=AllocateResponse)
def run_allocation(
    payload: AllocateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.budget <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rescue budget must be greater than 0 lakhs INR.",
        )

    total_businesses = db.query(Business).count()
    if total_businesses == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No businesses found in database. Run seed.py first.",
        )

    rows = (
        db.query(Business, Prediction)
        .join(Prediction, Business.business_id == Prediction.business_id)
        .filter(Prediction.risk_score > 0.5)
        .all()
    )

    records = [
        {
            "business_id": b.business_id,
            "sector": b.sector,
            "risk_score": float(p.risk_score),
            "cash_flow_to_debt": float(b.cash_flow_to_debt),
            "requested_capital_lakhs": float(b.requested_capital_lakhs),
        }
        for b, p in rows
    ]
    candidates_df = pd.DataFrame(records)
    result = ml_service.run_allocation(
        candidates_df,
        payload.budget,
        false_rescue_cost=payload.false_rescue_cost,
        missed_rescue_cost=payload.missed_rescue_cost,
    )

    alloc = Allocation(
        budget_lakhs=result["budget_lakhs"],
        n_candidates=result["n_candidates"],
        baseline_n_funded=result["baseline"]["n_funded"],
        baseline_spend=result["baseline"]["capital_deployed"],
        baseline_expected_value=result["baseline"]["expected_value"],
        baseline_businesses_json=json.dumps(result["baseline"]["businesses"]),
        optimizer_n_funded=result["optimizer"]["n_funded"],
        optimizer_spend=result["optimizer"]["capital_deployed"],
        optimizer_expected_value=result["optimizer"]["expected_value"],
        optimizer_businesses_json=json.dumps(result["optimizer"]["businesses"]),
        uplift_pct=result["uplift_pct"],
    )
    db.add(alloc)
    db.commit()
    db.refresh(alloc)

    return AllocateResponse(
        allocation_id=alloc.id,
        budget_lakhs=result["budget_lakhs"],
        n_candidates=result["n_candidates"],
        uplift_pct=result["uplift_pct"],
        baseline=result["baseline"],
        optimizer=result["optimizer"],
        skipped_by_optimizer=result.get("skipped_by_optimizer", []),
        picked_by_optimizer=result.get("picked_by_optimizer", []),
    )


@app.post("/businesses/{business_id}/counterfactual", response_model=CounterfactualResponse)
def business_counterfactual(
    business_id: str,
    payload: CounterfactualRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = db.query(Business).filter(Business.business_id == business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")

    pred = db.query(Prediction).filter(Prediction.business_id == business_id).first()
    risk_score = float(pred.risk_score) if pred else 0.0

    rows = (
        db.query(Business, Prediction)
        .join(Prediction, Business.business_id == Prediction.business_id)
        .filter(Prediction.risk_score > 0.5)
        .all()
    )
    records = [
        {
            "business_id": b.business_id,
            "sector": b.sector,
            "risk_score": float(p.risk_score),
            "cash_flow_to_debt": float(b.cash_flow_to_debt),
            "requested_capital_lakhs": float(b.requested_capital_lakhs),
        }
        for b, p in rows
    ]
    candidates_df = pd.DataFrame(records)
    base_alloc = ml_service.run_allocation(
        candidates_df,
        payload.budget,
        false_rescue_cost=payload.false_rescue_cost,
        missed_rescue_cost=payload.missed_rescue_cost,
    )
    funded_ids = [b["business_id"] for b in base_alloc["optimizer"]["businesses"]]
    currently_funded = business_id in funded_ids
    is_candidate = risk_score > 0.5

    if not is_candidate:
        return CounterfactualResponse(
            business_id=business_id,
            budget_lakhs=payload.budget,
            currently_funded=False,
            is_candidate=False,
            budget_counterfactual="Not eligible: distress risk score is 50% or below, so no rescue funding is triggered.",
            feature_counterfactual="Increase payment delay or reduce cash flow to debt above distress threshold (>50%) to enter candidate pool.",
            n_funded=base_alloc["optimizer"]["n_funded"],
            optimizer_expected_value=base_alloc["optimizer"]["expected_value"],
            funded_sample=funded_ids[:8],
        )

    if currently_funded:
        budget_msg = f"Already funded at Rs {payload.budget:.1f}L budget."
        # Check smallest budget cut that removes this business
        cut_found = None
        for step_b in range(int(max(1, payload.budget - 5)), 0, -5):
            test_res = ml_service.run_allocation(
                candidates_df,
                float(step_b),
                false_rescue_cost=payload.false_rescue_cost,
                missed_rescue_cost=payload.missed_rescue_cost,
            )
            if business_id not in {b["business_id"] for b in test_res["optimizer"]["businesses"]}:
                cut_found = step_b
                break
        if cut_found is not None:
            budget_msg = f"Currently funded at Rs {payload.budget:.1f}L; drops out if budget falls to Rs {cut_found:.1f}L."
        feature_msg = "No feature improvement needed to qualify; efficiency already beats competing candidates."
    else:
        # Find smallest budget increase (in 5L steps up to +250L) that funds this business
        budget_msg = f"Needs more than +Rs 250L additional budget (above Rs {payload.budget + 250:.1f}L) to enter funded set."
        for extra in range(5, 255, 5):
            test_b = payload.budget + extra
            test_res = ml_service.run_allocation(
                candidates_df,
                test_b,
                false_rescue_cost=payload.false_rescue_cost,
                missed_rescue_cost=payload.missed_rescue_cost,
            )
            if business_id in {b["business_id"] for b in test_res["optimizer"]["businesses"]}:
                budget_msg = f"Increasing total rescue budget by +Rs {extra:.0f}L (to Rs {test_b:.1f}L) moves {business_id} into the funded set."
                break

        # Find smallest single-feature change (cash_flow_to_debt or requested_capital_lakhs) that flips to funded
        feature_msg = "No single-feature adjustment within normal range flips funding at this budget; try increasing budget or lowering requested capital."
        base_features = {col: float(getattr(biz, col)) for col in FEATURE_COLS}
        found_flip = False

        # Test 1: reducing requested_capital_lakhs in 1L steps
        orig_cap = float(biz.requested_capital_lakhs)
        for delta_cap in [1.0, 2.0, 4.0, 6.0, 10.0]:
            new_cap = max(1.0, round(orig_cap - delta_cap, 1))
            if new_cap >= orig_cap:
                continue
            mod_df = candidates_df.copy()
            mod_df.loc[mod_df["business_id"] == business_id, "requested_capital_lakhs"] = new_cap
            test_res = ml_service.run_allocation(
                mod_df,
                payload.budget,
                false_rescue_cost=payload.false_rescue_cost,
                missed_rescue_cost=payload.missed_rescue_cost,
            )
            if business_id in {b["business_id"] for b in test_res["optimizer"]["businesses"]}:
                feature_msg = f"Reducing requested capital by Rs {orig_cap - new_cap:.1f}L (from Rs {orig_cap:.1f}L to Rs {new_cap:.1f}L) flips this case to funded."
                found_flip = True
                break

        # Test 2: improving cash_flow_to_debt via what-if model
        if not found_flip:
            orig_cf = base_features["cash_flow_to_debt"]
            for step_cf in [0.1, 0.2, 0.35, 0.5, 0.75]:
                new_cf = min(1.2, round(orig_cf + step_cf, 3))
                if new_cf <= orig_cf:
                    continue
                mod_features = {**base_features, "cash_flow_to_debt": new_cf}
                new_risk, _, _ = ml_service.predict_and_explain_one(mod_features)
                if new_risk <= 0.5:
                    continue
                mod_df = candidates_df.copy()
                mod_df.loc[mod_df["business_id"] == business_id, "cash_flow_to_debt"] = new_cf
                mod_df.loc[mod_df["business_id"] == business_id, "risk_score"] = new_risk
                test_res = ml_service.run_allocation(
                    mod_df,
                    payload.budget,
                    false_rescue_cost=payload.false_rescue_cost,
                    missed_rescue_cost=payload.missed_rescue_cost,
                )
                if business_id in {b["business_id"] for b in test_res["optimizer"]["businesses"]}:
                    feature_msg = f"Improving cash_flow_to_debt by +{new_cf - orig_cf:.2f} (to {new_cf:.2f}) raises recovery efficiency enough to get funded."
                    break

    return CounterfactualResponse(
        business_id=business_id,
        budget_lakhs=payload.budget,
        currently_funded=currently_funded,
        is_candidate=True,
        budget_counterfactual=budget_msg,
        feature_counterfactual=feature_msg,
        n_funded=base_alloc["optimizer"]["n_funded"],
        optimizer_expected_value=base_alloc["optimizer"]["expected_value"],
        funded_sample=funded_ids[:8],
    )


@app.post("/decisions", response_model=DecisionOut, status_code=status.HTTP_201_CREATED)
def create_decision(
    payload: DecisionCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alloc = db.query(Allocation).filter(Allocation.id == payload.allocation_id).first()
    if not alloc:
        raise HTTPException(status_code=404, detail="Allocation run not found")

    record = Decision(
        allocation_id=alloc.id,
        recommended_action=payload.recommended_action.strip(),
        decision=payload.decision.strip(),
        reason=payload.reason.strip(),
        decided_by=user.email,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return DecisionOut(
        id=record.id,
        allocation_id=record.allocation_id,
        recommended_action=record.recommended_action,
        decision=record.decision,
        reason=record.reason,
        decided_by=record.decided_by,
        created_at=record.created_at,
        budget_lakhs=alloc.budget_lakhs,
        baseline_expected_value=alloc.baseline_expected_value,
        optimizer_expected_value=alloc.optimizer_expected_value,
        optimizer_n_funded=alloc.optimizer_n_funded,
    )


@app.get("/decisions", response_model=List[DecisionOut])
def list_decisions(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Decision, Allocation)
        .join(Allocation, Decision.allocation_id == Allocation.id)
        .order_by(desc(Decision.created_at), desc(Decision.id))
        .all()
    )
    return [
        DecisionOut(
            id=d.id,
            allocation_id=d.allocation_id,
            recommended_action=d.recommended_action,
            decision=d.decision,
            reason=d.reason,
            decided_by=d.decided_by,
            created_at=d.created_at,
            budget_lakhs=a.budget_lakhs,
            baseline_expected_value=a.baseline_expected_value,
            optimizer_expected_value=a.optimizer_expected_value,
            optimizer_n_funded=a.optimizer_n_funded,
        )
        for d, a in rows
    ]


@app.get("/decisions/summary", response_model=DecisionSummaryOut)
def decisions_summary(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.query(Decision).all()
    total = len(rows)
    overrides = [d for d in rows if "approve" not in d.decision.lower()]
    override_count = len(overrides)
    override_rate = (override_count / total * 100.0) if total > 0 else 0.0

    counts: dict[str, int] = {}
    for d in overrides:
        key = d.reason.strip()
        counts[key] = counts.get(key, 0) + 1
    top_reasons = [
        {"reason": k, "count": v}
        for k, v in sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:5]
    ]
    return DecisionSummaryOut(
        total_decisions=total,
        override_count=override_count,
        override_rate_pct=round(override_rate, 1),
        top_override_reasons=top_reasons,
    )


@app.get("/sentinel", response_model=SentinelResponse)
def sentinel_timeline(
    quarter: str = Query(default="Q4"),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.query(Business).order_by(asc(Business.business_id)).limit(120).all()
    records = [
        {
            "business_id": b.business_id,
            "sector": b.sector,
            **{col: float(getattr(b, col)) for col in FEATURE_COLS},
        }
        for b in rows
    ]
    return ml_service.get_sentinel_quarter(pd.DataFrame(records), quarter)


@app.get("/model-info")
def model_info(_: User = Depends(get_current_user)):
    return load_model_metrics()
