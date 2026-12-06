"""Child safety reporting, secure attachment upload/download, and authorized status review."""

import secrets
from datetime import timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.database.base import new_uuid, utc_now
from app.database.session import get_db
from app.models.governance import ConsentRecord, NotificationPreference
from app.models.safety import ReportAttachment, SafetyAlert, SafetyReport
from app.models.user import ChildProfile, ParentChildRelationship, TeacherAssignment, User
from app.schemas.safety import AttachmentOut, ReportStatusUpdateRequest, SafetyReportOut
from app.security.audit import record_audit_log
from app.security.dependencies import (
    get_current_user,
    has_teacher_student_access,
    has_verified_guardian_access,
)
from app.security.tokens import sha256_hex
from app.services.alert_service import notify_verified_guardians_if_needed

router = APIRouter(prefix="/reports", tags=["Safety Reports"])

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".pdf", ".txt"}
ALLOWED_CONTENT_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "application/pdf",
    "text/plain",
}
VALID_CATEGORIES = {
    "cyberbullying",
    "threatening_messages",
    "suspicious_links",
    "online_harassment",
    "personal_info_request",
    "online_scam",
    "fake_job_offer",
    "upi_payment_fraud",
    "otp_account_security",
    "identity_theft",
    "social_engineering",
    "other",
}


def _validate_file_magic(ext: str, content: bytes) -> bool:
    if ext == ".png":
        return content.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in {".jpg", ".jpeg"}:
        return content.startswith(b"\xff\xd8\xff")
    if ext == ".webp":
        return content.startswith(b"RIFF") and b"WEBP" in content[:16]
    if ext == ".pdf":
        return content.startswith(b"%PDF-")
    if ext == ".txt":
        return b"\x00" not in content
    return False


def _can_access_report(db: Session, user: User, report: SafetyReport) -> bool:
    if user.role == "admin":
        return True
    if report.reporter_id == user.id:
        return True
    if user.role == "parent" and has_verified_guardian_access(db, user.id, report.reporter_id):
        consent = db.scalar(
            select(ConsentRecord)
            .where(
                ConsentRecord.child_id == report.reporter_id,
                ConsentRecord.consent_type == "report_evidence_retention",
            )
            .order_by(ConsentRecord.created_at.desc())
        )
        return consent.granted if consent is not None else True
    if user.role == "teacher" and has_teacher_student_access(db, user.id, report.reporter_id):
        return True
    return False


def _serialize_report(db: Session, report: SafetyReport) -> SafetyReportOut:
    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == report.reporter_id))
    reporter = db.get(User, report.reporter_id)
    alias = cp.display_alias if cp else (reporter.full_name if reporter else "User")
    return SafetyReportOut(
        id=report.id,
        reference_number=report.reference_number,
        reporter_id=report.reporter_id,
        reporter_alias=alias,
        school_id=report.school_id,
        category=report.category,
        severity_level=report.severity_level,
        description=report.description,
        status=report.status,
        review_notes=report.review_notes,
        attachment_count=len(report.attachments),
        attachments=[
            AttachmentOut(
                id=a.id,
                original_filename=a.original_filename,
                content_type=a.content_type,
                byte_size=a.byte_size,
            )
            for a in report.attachments
        ],
        created_at=report.created_at,
        updated_at=report.updated_at,
    )


@router.post("", response_model=SafetyReportOut, status_code=status.HTTP_201_CREATED)
@limiter.limit("20/minute")
async def submit_report(
    request: Request,
    category: str = Form(...),
    severity_level: str = Form("medium"),
    description: Optional[str] = Form(None),
    attachment: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    cat = category.strip().lower()
    if cat not in VALID_CATEGORIES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid report category.")

    sev = severity_level.strip().lower()
    if sev not in {"low", "medium", "high", "urgent_human_review"}:
        sev = "medium"

    attachment_payload: tuple[str, str, str, bytes] | None = None
    if attachment is not None and attachment.filename:
        safe_orig = Path(attachment.filename).name[:200]
        ext = Path(safe_orig).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported attachment extension. Allowed: PNG, JPG, WEBP, PDF, TXT.",
            )
        if attachment.content_type and attachment.content_type.lower() not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported attachment MIME type.",
            )
        content = await attachment.read()
        if not content or len(content) > settings.MAX_ATTACHMENT_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Attachment must be between 1 byte and {settings.MAX_ATTACHMENT_BYTES // (1024 * 1024)} MB.",
            )
        if not _validate_file_magic(ext, content):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Attachment file header does not match its declared extension.",
            )
        attachment_payload = (
            safe_orig,
            ext,
            attachment.content_type or "application/octet-stream",
            content,
        )

    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == current_user.id))
    pref = db.scalar(select(NotificationPreference).where(NotificationPreference.user_id == current_user.id))
    retention_days = pref.data_retention_days if pref else 90

    now = utc_now()
    ref = f"KS-{now.strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"

    report = SafetyReport(
        reference_number=ref,
        reporter_id=current_user.id,
        school_id=cp.school_id if cp else None,
        category=cat,
        severity_level=sev,
        description=description.strip()[:3000] if description else None,
        status="submitted",
        retention_expires_at=now + timedelta(days=retention_days),
    )
    db.add(report)
    db.flush()

    if attachment_payload is not None:
        safe_orig, ext, content_type, content = attachment_payload
        storage_dir = Path(settings.ATTACHMENT_STORAGE_DIR)
        storage_dir.mkdir(parents=True, exist_ok=True)
        storage_key = f"{new_uuid()}{ext}"
        target_path = (storage_dir / storage_key).resolve()
        if not str(target_path).startswith(str(storage_dir.resolve())):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid storage path.")

        target_path.write_bytes(content)
        db.add(
            ReportAttachment(
                report_id=report.id,
                original_filename=safe_orig,
                storage_key=storage_key,
                content_type=content_type,
                byte_size=len(content),
                sha256_checksum=sha256_hex(content.hex()),
            )
        )

    if current_user.role in {"child", "teen"}:
        notify_verified_guardians_if_needed(
            db,
            child_id=current_user.id,
            source_type="safety_report",
            source_id=report.id,
            risk_level=sev,
            summary_message=(
                f"Your child submitted a safety report ({cat.replace('_', ' ')}, ref {ref}). "
                "Open KidShield to review status and offer support."
            ),
            origin_type="human_reviewed",
        )

    record_audit_log(
        db,
        actor_id=current_user.id,
        action="safety_report_submitted",
        resource_type="safety_report",
        resource_id=report.id,
        request=request,
        metadata={"category": cat, "reference_number": ref},
    )
    db.commit()
    db.refresh(report)
    return _serialize_report(db, report)


@router.get("", response_model=list[SafetyReportOut])
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(SafetyReport).order_by(SafetyReport.created_at.desc())
    if current_user.role == "admin":
        reports = db.scalars(stmt.limit(100)).all()
    elif current_user.role == "child":
        reports = db.scalars(stmt.where(SafetyReport.reporter_id == current_user.id)).all()
    elif current_user.role == "parent":
        child_ids = db.scalars(
            select(ParentChildRelationship.child_id).where(
                ParentChildRelationship.parent_id == current_user.id,
                ParentChildRelationship.status == "verified",
            )
        ).all()
        allowed_ids = [current_user.id, *child_ids]
        reports = db.scalars(stmt.where(SafetyReport.reporter_id.in_(allowed_ids))).all()
    elif current_user.role == "teacher":
        student_ids = db.scalars(
            select(TeacherAssignment.student_id).where(
                TeacherAssignment.teacher_id == current_user.id,
                TeacherAssignment.is_active.is_(True),
            )
        ).all()
        allowed_ids = [current_user.id, *student_ids]
        reports = db.scalars(stmt.where(SafetyReport.reporter_id.in_(allowed_ids))).all()
    else:
        reports = []

    return [_serialize_report(db, r) for r in reports if _can_access_report(db, current_user, r)]


@router.get("/{report_id}", response_model=SafetyReportOut)
def get_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(SafetyReport, report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if not _can_access_report(db, current_user, report):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this report.")
    return _serialize_report(db, report)


@router.get("/{report_id}/attachments/{attachment_id}")
def download_attachment(
    report_id: str,
    attachment_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(SafetyReport, report_id)
    if not report or not _can_access_report(db, current_user, report):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this attachment.")

    att = db.get(ReportAttachment, attachment_id)
    if not att or att.report_id != report.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found.")

    settings = get_settings()
    storage_dir = Path(settings.ATTACHMENT_STORAGE_DIR).resolve()
    file_path = (storage_dir / att.storage_key).resolve()
    if not file_path.is_relative_to(storage_dir):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid attachment path.")
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment file missing.")

    return FileResponse(
        path=file_path,
        media_type=att.content_type,
        filename=att.original_filename,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.patch("/{report_id}/status", response_model=SafetyReportOut)
def update_report_status(
    report_id: str,
    payload: ReportStatusUpdateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in {"teacher", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only authorized teachers or admins can update report status.")

    report = db.get(SafetyReport, report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if current_user.role == "teacher" and not has_teacher_student_access(db, current_user.id, report.reporter_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Report does not belong to your assigned students.")

    report.status = payload.status
    report.reviewed_by = current_user.id
    if payload.review_notes is not None:
        report.review_notes = payload.review_notes.strip()

    # Mark or issue human-reviewed update for verified guardians
    guardian_ids = db.scalars(
        select(ParentChildRelationship.parent_id).where(
            ParentChildRelationship.child_id == report.reporter_id,
            ParentChildRelationship.status == "verified",
        )
    ).all()
    for gid in guardian_ids:
        db.add(
            SafetyAlert(
                child_id=report.reporter_id,
                recipient_id=gid,
                source_type="safety_report",
                source_id=report.id,
                alert_level="informational",
                origin_type="human_reviewed",
                summary_message=(
                    f"Human review update for report {report.reference_number}: "
                    f"status is now '{report.status.replace('_', ' ')}'."
                ),
                status="unread",
            )
        )

    record_audit_log(
        db,
        actor_id=current_user.id,
        action="safety_report_status_updated",
        resource_type="safety_report",
        resource_id=report.id,
        request=request,
        metadata={"new_status": report.status},
    )
    db.commit()
    db.refresh(report)
    return _serialize_report(db, report)
