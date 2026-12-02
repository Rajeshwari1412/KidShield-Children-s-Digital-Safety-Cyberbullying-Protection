"""Parent dashboard, verified guardian-child linking, and alert history endpoints."""

from collections import Counter
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.base import utc_now
from app.database.session import get_db
from app.models.governance import ConsentRecord
from app.models.safety import SafetyAlert, SafetyAnalysis, SafetyReport
from app.models.user import ChildProfile, ParentChildRelationship, User
from app.schemas.dashboard import ParentLinkRequest, ParentLinkVerifyRequest
from app.schemas.safety import AlertUpdateRequest, SafetyAlertOut
from app.security.audit import record_audit_log
from app.security.dependencies import require_roles
from app.security.tokens import generate_verification_code, sha256_hex

router = APIRouter(prefix="/parent", tags=["Parent Dashboard"])


@router.post("/link/request")
def request_child_link(
    payload: ParentLinkRequest,
    request: Request,
    parent: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    child = db.scalar(
        select(User).where(
            User.email == payload.child_email.lower().strip(),
            User.role.in_(["child", "teen"]),
            User.is_active.is_(True),
        )
    )
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active child account found with that email.",
        )

    code = generate_verification_code()
    existing = db.scalar(
        select(ParentChildRelationship).where(
            ParentChildRelationship.parent_id == parent.id,
            ParentChildRelationship.child_id == child.id,
        )
    )
    if existing:
        if existing.status == "verified":
            return {"message": "Child account is already verified and linked.", "status": "verified"}
        existing.verification_code_hash = sha256_hex(code)
        existing.status = "pending"
    else:
        db.add(
            ParentChildRelationship(
                parent_id=parent.id,
                child_id=child.id,
                verification_code_hash=sha256_hex(code),
                status="pending",
            )
        )

    record_audit_log(
        db,
        actor_id=parent.id,
        action="parent_link_requested",
        resource_type="parent_child_relationship",
        resource_id=child.id,
        request=request,
    )
    db.commit()

    resp = {
        "message": "Guardian link request created. Child confirmation or verification code is required.",
        "status": "pending",
    }
    if settings.ENVIRONMENT in {"development", "test"}:
        resp["verification_code_preview"] = code
    return resp


@router.post("/link/verify")
def verify_child_link(
    payload: ParentLinkVerifyRequest,
    request: Request,
    parent: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    child = db.scalar(
        select(User).where(User.email == payload.child_email.lower().strip(), User.role.in_(["child", "teen"]))
    )
    if not child:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child account not found.")

    rel = db.scalar(
        select(ParentChildRelationship).where(
            ParentChildRelationship.parent_id == parent.id,
            ParentChildRelationship.child_id == child.id,
        )
    )
    if not rel or rel.verification_code_hash != sha256_hex(payload.verification_code.strip().upper()):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification code.")

    now = utc_now()
    rel.status = "verified"
    rel.verified_at = now
    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == child.id))
    if cp:
        cp.guardian_verified = True

    for ctype in ("guardian_linking", "alert_sharing"):
        if not db.scalar(
            select(ConsentRecord).where(
                ConsentRecord.child_id == child.id,
                ConsentRecord.guardian_id == parent.id,
                ConsentRecord.consent_type == ctype,
            )
        ):
            db.add(
                ConsentRecord(
                    child_id=child.id,
                    guardian_id=parent.id,
                    consent_type=ctype,
                    granted=True,
                    policy_version="1.0",
                    granted_at=now,
                )
            )

    record_audit_log(
        db,
        actor_id=parent.id,
        action="parent_link_verified",
        resource_type="parent_child_relationship",
        resource_id=rel.id,
        request=request,
    )
    db.commit()
    return {"message": "Guardian link verified successfully.", "status": "verified"}


@router.get("/dashboard")
def get_parent_dashboard(
    parent: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    rels = db.scalars(
        select(ParentChildRelationship).where(
            ParentChildRelationship.parent_id == parent.id,
            ParentChildRelationship.status.in_(["verified", "pending"]),
        )
    ).all()

    now = utc_now()
    week_ago = now - timedelta(days=7)

    children_cards = []
    for rel in rels:
        cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == rel.child_id))
        if rel.status != "verified":
            children_cards.append(
                {
                    "relationship_id": rel.id,
                    "child_id": rel.child_id,
                    "display_alias": cp.display_alias if cp else "Child",
                    "age_group": cp.age_group if cp else "11_13",
                    "status": rel.status,
                    "total_analyses_7d": 0,
                    "total_alerts_unread": 0,
                    "repeated_concern_flag": False,
                    "risk_distribution": [],
                    "weekly_trend": [],
                }
            )
            continue

        analyses = db.scalars(
            select(SafetyAnalysis).where(
                SafetyAnalysis.user_id == rel.child_id,
                SafetyAnalysis.created_at >= week_ago,
            )
        ).all()

        unread_alerts = db.scalars(
            select(SafetyAlert).where(
                SafetyAlert.child_id == rel.child_id,
                SafetyAlert.recipient_id == parent.id,
                SafetyAlert.status == "unread",
            )
        ).all()

        concern_count = sum(
            1 for a in analyses if a.risk_level in {"medium", "high", "urgent_human_review"}
        )
        cat_counts = Counter(
            a.predicted_category for a in analyses if a.predicted_category != "safe_benign"
        )

        # Build 7-day trend buckets
        trend = []
        for offset in range(6, -1, -1):
            day_dt = (now - timedelta(days=offset)).date()
            day_str = day_dt.strftime("%a")
            day_checks = [a for a in analyses if a.created_at.date() == day_dt]
            day_concerns = sum(
                1 for a in day_checks if a.risk_level in {"medium", "high", "urgent_human_review"}
            )
            trend.append({"day": day_str, "checks": len(day_checks), "concerns": day_concerns})

        children_cards.append(
            {
                "relationship_id": rel.id,
                "child_id": rel.child_id,
                "display_alias": cp.display_alias if cp else "Child",
                "age_group": cp.age_group if cp else "11_13",
                "status": rel.status,
                "total_analyses_7d": len(analyses),
                "total_alerts_unread": len(unread_alerts),
                "repeated_concern_flag": concern_count >= 3,
                "risk_distribution": [
                    {"category": k.replace("_", " "), "count": v}
                    for k, v in cat_counts.items()
                ],
                "weekly_trend": trend,
            }
        )

    verified_child_ids = [r.child_id for r in rels if r.status == "verified"]
    recent_reports = []
    if verified_child_ids:
        consent_allowed_ids = []
        for cid in verified_child_ids:
            consent = db.scalar(
                select(ConsentRecord)
                .where(
                    ConsentRecord.child_id == cid,
                    ConsentRecord.consent_type == "report_evidence_retention",
                )
                .order_by(ConsentRecord.created_at.desc())
            )
            if consent is None or consent.granted:
                consent_allowed_ids.append(cid)

        if consent_allowed_ids:
            reps = db.scalars(
                select(SafetyReport)
                .where(SafetyReport.reporter_id.in_(consent_allowed_ids))
                .order_by(SafetyReport.created_at.desc())
                .limit(10)
            ).all()
            recent_reports = [
                {
                    "id": r.id,
                    "reference_number": r.reference_number,
                    "category": r.category,
                    "severity_level": r.severity_level,
                    "status": r.status,
                    "created_at": r.created_at,
                }
                for r in reps
            ]

    return {
        "children": children_cards,
        "recent_reports": recent_reports,
        "privacy_note": "Only safety summaries and consent-approved reports are shown—private messages are never exposed.",
    }


@router.get("/alerts", response_model=list[SafetyAlertOut])
def get_parent_alerts(
    parent: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    alerts = db.scalars(
        select(SafetyAlert)
        .where(SafetyAlert.recipient_id == parent.id)
        .order_by(SafetyAlert.created_at.desc())
        .limit(50)
    ).all()

    out = []
    for a in alerts:
        cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == a.child_id))
        out.append(
            SafetyAlertOut(
                id=a.id,
                child_id=a.child_id,
                child_alias=cp.display_alias if cp else "Child",
                recipient_id=a.recipient_id,
                source_type=a.source_type,
                source_id=a.source_id,
                alert_level=a.alert_level,
                origin_type=a.origin_type,
                summary_message=a.summary_message,
                status=a.status,
                acknowledged_at=a.acknowledged_at,
                created_at=a.created_at,
            )
        )
    return out


@router.patch("/alerts/{alert_id}", response_model=SafetyAlertOut)
def update_alert_status(
    alert_id: str,
    payload: AlertUpdateRequest,
    parent: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    alert = db.get(SafetyAlert, alert_id)
    if not alert or alert.recipient_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")

    alert.status = payload.status
    if payload.status == "acknowledged" and alert.acknowledged_at is None:
        alert.acknowledged_at = utc_now()
    db.commit()
    db.refresh(alert)

    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == alert.child_id))
    return SafetyAlertOut(
        id=alert.id,
        child_id=alert.child_id,
        child_alias=cp.display_alias if cp else "Child",
        recipient_id=alert.recipient_id,
        source_type=alert.source_type,
        source_id=alert.source_id,
        alert_level=alert.alert_level,
        origin_type=alert.origin_type,
        summary_message=alert.summary_message,
        status=alert.status,
        acknowledged_at=alert.acknowledged_at,
        created_at=alert.created_at,
    )
