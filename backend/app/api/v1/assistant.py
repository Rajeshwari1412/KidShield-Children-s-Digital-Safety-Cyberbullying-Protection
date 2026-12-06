"""AI Digital Safety Assistant endpoint with privacy minimization and embedded URL inspection."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.rate_limit import limiter
from app.database.session import get_db
from app.models.safety import SafetyAssistantLog
from app.models.user import User
from app.schemas.safety import AssistantAskRequest, AssistantAskResponse, AssistantUrlFinding
from app.security.dependencies import get_current_user
from app.security.tokens import sha256_hex
from app.services.ml_service import ask_safety_assistant
from app.services.url_analyzer import analyze_url_safety

router = APIRouter(prefix="/assistant", tags=["AI Safety Assistant"])


@router.post("/ask", response_model=AssistantAskResponse)
@limiter.limit("40/minute")
def ask_assistant(
    payload: AssistantAskRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = payload.question.strip()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a question or paste a message to check.",
        )

    age_group = payload.age_group or current_user.age_group or "26_59"
    try:
        res = ask_safety_assistant(
            question=question,
            age_group=age_group,
            context_type=payload.context_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    url_findings: list[AssistantUrlFinding] = []
    for raw_url in res.extracted_urls:
        try:
            u_res = analyze_url_safety(raw_url)
            url_findings.append(
                AssistantUrlFinding(
                    normalized_host=u_res.normalized_host,
                    risk_classification=u_res.risk_classification,
                    indicators=u_res.indicators,
                )
            )
        except ValueError:
            continue

    log = SafetyAssistantLog(
        user_id=current_user.id,
        input_hash=sha256_hex(question),
        topic_category=res.topic_category,
        risk_level=res.risk_level,
        age_group=age_group,
        has_embedded_url=bool(res.extracted_urls),
        sensitive_redacted=res.sensitive_redacted,
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return AssistantAskResponse(
        log_id=log.id,
        topic_category=res.topic_category,
        topic_label=res.topic_label,
        risk_level=res.risk_level,
        confidence_score=res.confidence_score,
        is_uncertain=res.is_uncertain,
        answer=res.answer,
        checklist=res.checklist,
        extracted_urls=res.extracted_urls,
        url_findings=url_findings,
        sensitive_redacted=res.sensitive_redacted,
        disclaimer=res.disclaimer,
    )
