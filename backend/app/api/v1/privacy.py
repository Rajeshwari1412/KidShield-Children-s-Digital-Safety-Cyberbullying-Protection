"""Privacy settings, guardian consent controls, pending link approvals, and data export."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import utc_now
from app.database.session import get_db
from app.models.governance import ConsentRecord, NotificationPreference
from app.models.safety import SafetyAnalysis, SafetyReport, UrlAnalysis
from app.models.user import ChildProfile, ParentChildRelationship, User
from app.schemas.dashboard import ConsentUpdateRequest, NotificationPrefUpdateRequest
from app.security.audit import record_audit_log
from app.security.dependencies import get_current_user, has_verified_guardian_access

router = APIRouter(prefix="/privacy", tags=["Privacy & Consents"])


@router.get("/pending-links")
def get_pending_guardian_links(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in {"child", "teen"}:
        return []
    rels = db.scalars(
        select(ParentChildRelationship).where(
            ParentChildRelationship.child_id == current_user.id,
            ParentChildRelationship.status == "pending",
        )
    ).all()
    out = []
    for r in rels:
        parent = db.get(User, r.parent_id)
        if parent:
            out.append(
                {
                    "id": r.id,
                    "parent_id": parent.id,
                    "parent_name": parent.full_name,
                    "parent_email": parent.email,
                    "status": r.status,
                    "created_at": r.created_at,
                }
            )
    return out


@router.post("/pending-links/{rel_id}/respond")
def respond_to_guardian_link(
    rel_id: str,
    approve: bool,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rel = db.get(ParentChildRelationship, rel_id)
    if not rel or rel.child_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pending link not found.")

    now = utc_now()
    if approve:
        rel.status = "verified"
        rel.verified_at = now
        cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == current_user.id))
        if cp:
            cp.guardian_verified = True
        for ctype in ("guardian_linking", "alert_sharing"):
            existing_consent = db.scalar(
                select(ConsentRecord).where(
                    ConsentRecord.child_id == current_user.id,
                    ConsentRecord.guardian_id == rel.parent_id,
                    ConsentRecord.consent_type == ctype,
                )
            )
            if existing_consent:
                existing_consent.granted = True
                existing_consent.granted_at = now
                existing_consent.revoked_at = None
            else:
                db.add(
                    ConsentRecord(
                        child_id=current_user.id,
                        guardian_id=rel.parent_id,
                        consent_type=ctype,
                        granted=True,
                        policy_version="1.0",
                        granted_at=now,
                    )
                )
    else:
        rel.status = "revoked"

    record_audit_log(
        db,
        actor_id=current_user.id,
        action="child_responded_guardian_link",
        resource_type="parent_child_relationship",
        resource_id=rel.id,
        request=request,
        metadata={"approved": approve},
    )
    db.commit()
    return {"status": rel.status}


@router.get("/consents")
def list_consents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role in {"child", "teen"}:
        rows = db.scalars(
            select(ConsentRecord)
            .where(ConsentRecord.child_id == current_user.id)
            .order_by(ConsentRecord.created_at.desc())
        ).all()
    elif current_user.role == "parent":
        child_ids = db.scalars(
            select(ParentChildRelationship.child_id).where(
                ParentChildRelationship.parent_id == current_user.id,
                ParentChildRelationship.status == "verified",
            )
        ).all()
        rows = (
            db.scalars(
                select(ConsentRecord)
                .where(ConsentRecord.child_id.in_(child_ids))
                .order_by(ConsentRecord.created_at.desc())
            ).all()
            if child_ids
            else []
        )
    else:
        rows = []

    return [
        {
            "id": r.id,
            "child_id": r.child_id,
            "consent_type": r.consent_type,
            "granted": r.granted,
            "policy_version": r.policy_version,
            "granted_at": r.granted_at,
            "revoked_at": r.revoked_at,
        }
        for r in rows
    ]


@router.put("/consents")
def update_consent(
    payload: ConsentUpdateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role in {"child", "teen"}:
        if payload.child_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot edit another user's consent.")
        guardian_id = None
    elif current_user.role == "parent":
        if not has_verified_guardian_access(db, current_user.id, payload.child_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Verified guardian link required.")
        guardian_id = current_user.id
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role cannot manage child consent.")

    now = utc_now()
    rec = db.scalar(
        select(ConsentRecord).where(
            ConsentRecord.child_id == payload.child_id,
            ConsentRecord.consent_type == payload.consent_type,
        )
    )
    if rec:
        rec.granted = payload.granted
        if payload.granted:
            rec.granted_at = now
            rec.revoked_at = None
        else:
            rec.revoked_at = now
    else:
        rec = ConsentRecord(
            child_id=payload.child_id,
            guardian_id=guardian_id,
            consent_type=payload.consent_type,
            granted=payload.granted,
            policy_version="1.0",
            granted_at=now if payload.granted else None,
            revoked_at=None if payload.granted else now,
        )
        db.add(rec)

    record_audit_log(
        db,
        actor_id=current_user.id,
        action="consent_updated",
        resource_type="consent_record",
        resource_id=payload.child_id,
        request=request,
        metadata={"consent_type": payload.consent_type, "granted": payload.granted},
    )
    db.commit()
    return {"consent_type": rec.consent_type, "granted": rec.granted}


@router.get("/preferences")
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = db.scalar(
        select(NotificationPreference).where(NotificationPreference.user_id == current_user.id)
    )
    if not pref:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return {
        "in_app_enabled": pref.in_app_enabled,
        "email_digest_enabled": pref.email_digest_enabled,
        "min_alert_level": pref.min_alert_level,
        "data_retention_days": pref.data_retention_days,
    }


@router.put("/preferences")
def update_preferences(
    payload: NotificationPrefUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = db.scalar(
        select(NotificationPreference).where(NotificationPreference.user_id == current_user.id)
    )
    if not pref:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
    pref.in_app_enabled = payload.in_app_enabled
    pref.email_digest_enabled = payload.email_digest_enabled
    pref.min_alert_level = payload.min_alert_level
    pref.data_retention_days = payload.data_retention_days
    db.commit()
    return {
        "in_app_enabled": pref.in_app_enabled,
        "email_digest_enabled": pref.email_digest_enabled,
        "min_alert_level": pref.min_alert_level,
        "data_retention_days": pref.data_retention_days,
    }


@router.get("/export")
def export_my_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Data access export of user's own profile, minimized check counts, and reports."""
    text_count = len(db.scalars(select(SafetyAnalysis.id).where(SafetyAnalysis.user_id == current_user.id)).all())
    url_count = len(db.scalars(select(UrlAnalysis.id).where(UrlAnalysis.user_id == current_user.id)).all())
    reports = db.scalars(select(SafetyReport).where(SafetyReport.reporter_id == current_user.id)).all()
    return {
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role,
            "created_at": current_user.created_at,
        },
        "minimized_checks_summary": {
            "text_checks_count": text_count,
            "url_checks_count": url_count,
            "note": "Raw text of safety checks is never persisted.",
        },
        "submitted_reports": [
            {
                "reference_number": r.reference_number,
                "category": r.category,
                "status": r.status,
                "created_at": r.created_at,
            }
            for r in reports
        ],
    }
