"""Privacy-preserving alert evaluation & creation respecting guardian consent."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.governance import ConsentRecord, NotificationPreference
from app.models.safety import SafetyAlert
from app.models.user import ParentChildRelationship

LEVEL_RANK = {
    "safe": 0,
    "low_risk": 0,
    "unknown": 1,
    "informational": 1,
    "low": 1,
    "suspicious": 2,
    "medium": 2,
    "high": 3,
    "high_risk": 3,
    "urgent_human_review": 4,
}

ALERT_LEVEL_MAP = {
    "low": "low",
    "unknown": "informational",
    "suspicious": "medium",
    "medium": "medium",
    "high": "high",
    "high_risk": "high",
    "urgent_human_review": "urgent_human_review",
}


def _has_alert_sharing_consent(db: Session, child_id: str, parent_id: str) -> bool:
    """Check if alert sharing is allowed (defaults allowed when guardian link verified unless revoked)."""
    stmt = (
        select(ConsentRecord)
        .where(
            ConsentRecord.child_id == child_id,
            ConsentRecord.guardian_id == parent_id,
            ConsentRecord.consent_type == "alert_sharing",
        )
        .order_by(ConsentRecord.created_at.desc())
    )
    record = db.scalar(stmt)
    if record is None:
        return True
    return record.granted


def notify_verified_guardians_if_needed(
    db: Session,
    *,
    child_id: str,
    source_type: str,
    source_id: str,
    risk_level: str,
    summary_message: str,
    origin_type: str = "ai_generated",
) -> int:
    """Create privacy-minimized alerts for verified guardians whose thresholds match.

    Never auto-escalates low/safe noise; sends only minimized category summary.
    """
    rank = LEVEL_RANK.get(risk_level, 0)
    if rank < LEVEL_RANK["medium"]:
        return 0

    alert_level = ALERT_LEVEL_MAP.get(risk_level, "medium")

    rels = db.scalars(
        select(ParentChildRelationship).where(
            ParentChildRelationship.child_id == child_id,
            ParentChildRelationship.status == "verified",
        )
    ).all()

    created = 0
    for rel in rels:
        if not _has_alert_sharing_consent(db, child_id, rel.parent_id):
            continue

        pref = db.scalar(
            select(NotificationPreference).where(
                NotificationPreference.user_id == rel.parent_id
            )
        )
        min_rank = LEVEL_RANK.get(pref.min_alert_level if pref else "medium", 2)
        in_app_enabled = pref.in_app_enabled if pref else True

        if not in_app_enabled or rank < min_rank:
            continue

        db.add(
            SafetyAlert(
                child_id=child_id,
                recipient_id=rel.parent_id,
                source_type=source_type,
                source_id=source_id,
                alert_level=alert_level,
                origin_type=origin_type,
                summary_message=summary_message[:500],
                status="unread",
            )
        )
        created += 1
    return created
