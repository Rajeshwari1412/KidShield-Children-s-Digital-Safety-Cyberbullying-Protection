"""Text safety analysis and SSRF-hardened URL safety checking endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rate_limit import limiter
from app.database.session import get_db
from app.models.safety import ModelVersion, SafetyAnalysis, SafetyAssistantLog, UrlAnalysis
from app.models.user import ChildProfile, User
from app.schemas.safety import (
    TextAnalyzeRequest,
    TextAnalyzeResponse,
    UrlAnalyzeRequest,
    UrlAnalyzeResponse,
)
from app.security.dependencies import get_current_user
from app.security.tokens import sha256_hex
from app.services.alert_service import notify_verified_guardians_if_needed
from app.services.ml_service import analyze_text_with_ml
from app.services.url_analyzer import analyze_url_safety

router = APIRouter(prefix="/analyze", tags=["Safety Analysis"])


@router.post("/text", response_model=TextAnalyzeResponse)
@limiter.limit("40/minute")
def analyze_text(
    payload: TextAnalyzeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    text = payload.text.strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter some message text to check.",
        )

    age_group = payload.age_group
    if not age_group:
        if current_user.role in {"child", "teen"}:
            cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == current_user.id))
            age_group = cp.age_group if cp else current_user.age_group
        else:
            age_group = current_user.age_group or "26_59"

    try:
        pred = analyze_text_with_ml(text=text, age_group=age_group)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    model_ver = db.scalar(select(ModelVersion).where(ModelVersion.is_active.is_(True)))
    # Store ONLY minimized metadata — NEVER store raw message text or credentials
    record = SafetyAnalysis(
        user_id=current_user.id,
        model_version_id=model_ver.id if model_ver else None,
        input_hash=sha256_hex(text),
        predicted_category=pred.predicted_category,
        risk_level=pred.risk_level,
        confidence_score=pred.confidence_score,
        explanation_age_group=age_group,
        indicators_json=pred.indicators,
        is_uncertain=pred.is_uncertain,
    )
    db.add(record)
    db.flush()

    alert_created = False
    if current_user.role in {"child", "teen"}:
        alerts_sent = notify_verified_guardians_if_needed(
            db,
            child_id=current_user.id,
            source_type="text_analysis",
            source_id=record.id,
            risk_level=pred.risk_level,
            summary_message=(
                f"Automated safety check flagged '{pred.category_label}' "
                f"(level: {pred.risk_level.replace('_', ' ')}). "
                "Raw message text is kept private unless your child submits a report."
            ),
            origin_type="ai_generated",
        )
        alert_created = alerts_sent > 0

    db.commit()
    return TextAnalyzeResponse(
        analysis_id=record.id,
        predicted_category=pred.predicted_category,
        category_label=pred.category_label,
        risk_level=pred.risk_level,
        confidence_score=pred.confidence_score,
        is_uncertain=pred.is_uncertain,
        requires_human_review=pred.requires_human_review,
        context_note=pred.context_note,
        indicators=pred.indicators,
        explanation=pred.explanation,
        suggested_actions=pred.suggested_actions,
        disclaimer=pred.disclaimer,
        alert_created=alert_created,
    )


@router.post("/url", response_model=UrlAnalyzeResponse)
@limiter.limit("40/minute")
def analyze_url(
    payload: UrlAnalyzeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        res = analyze_url_safety(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    record = UrlAnalysis(
        user_id=current_user.id,
        normalized_host=res.normalized_host,
        scheme=res.scheme,
        sanitized_path_summary=res.sanitized_path_summary,
        risk_classification=res.risk_classification,
        indicators_json=res.indicators,
        tls_checked=res.tls_checked,
        explanation_text=res.explanation,
    )
    db.add(record)
    db.flush()

    alert_created = False
    if current_user.role in {"child", "teen"} and res.risk_classification in {"suspicious", "high_risk"}:
        alerts_sent = notify_verified_guardians_if_needed(
            db,
            child_id=current_user.id,
            source_type="url_analysis",
            source_id=record.id,
            risk_level=res.risk_classification,
            summary_message=(
                f"Link safety check flagged '{res.normalized_host}' as "
                f"{res.risk_classification.replace('_', ' ')}."
            ),
            origin_type="ai_generated",
        )
        alert_created = alerts_sent > 0

    db.commit()
    return UrlAnalyzeResponse(
        analysis_id=record.id,
        normalized_host=res.normalized_host,
        scheme=res.scheme,
        risk_classification=res.risk_classification,
        indicators=res.indicators,
        tls_checked=res.tls_checked,
        explanation=res.explanation,
        recommended_actions=res.recommended_actions,
        disclaimer=res.disclaimer,
        alert_created=alert_created,
    )


@router.get("/history")
def get_my_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    text_rows = db.scalars(
        select(SafetyAnalysis)
        .where(SafetyAnalysis.user_id == current_user.id)
        .order_by(SafetyAnalysis.created_at.desc())
        .limit(15)
    ).all()
    url_rows = db.scalars(
        select(UrlAnalysis)
        .where(UrlAnalysis.user_id == current_user.id)
        .order_by(UrlAnalysis.created_at.desc())
        .limit(15)
    ).all()
    assistant_rows = db.scalars(
        select(SafetyAssistantLog)
        .where(SafetyAssistantLog.user_id == current_user.id)
        .order_by(SafetyAssistantLog.created_at.desc())
        .limit(15)
    ).all()

    return {
        "text_checks": [
            {
                "id": r.id,
                "predicted_category": r.predicted_category,
                "risk_level": r.risk_level,
                "confidence_score": r.confidence_score,
                "is_uncertain": r.is_uncertain,
                "created_at": r.created_at,
            }
            for r in text_rows
        ],
        "url_checks": [
            {
                "id": r.id,
                "normalized_host": r.normalized_host,
                "risk_classification": r.risk_classification,
                "indicators": r.indicators_json,
                "created_at": r.created_at,
            }
            for r in url_rows
        ],
        "assistant_checks": [
            {
                "id": r.id,
                "topic_category": r.topic_category,
                "risk_level": r.risk_level,
                "has_embedded_url": r.has_embedded_url,
                "created_at": r.created_at,
            }
            for r in assistant_rows
        ],
    }
