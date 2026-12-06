"""Administrator governance, school & teacher-assignment management, analytics, and audit logs."""

from collections import Counter
from datetime import timedelta
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.base import utc_now
from app.database.session import get_db
from app.models.governance import AuditLog
from app.models.safety import ModelVersion, ReportAttachment, SafetyAnalysis, SafetyReport, UrlAnalysis
from app.models.user import School, TeacherAssignment, User
from app.schemas.dashboard import (
    AdminUserUpdateRequest,
    SchoolCreateRequest,
    TeacherAssignmentCreateRequest,
)
from app.security.audit import record_audit_log
from app.security.dependencies import require_roles
from app.services.ml_service import get_ml_evaluation_report

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/overview")
def get_admin_overview(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.scalars(select(User)).all()
    reports = db.scalars(select(SafetyReport)).all()
    analyses = db.scalars(select(SafetyAnalysis)).all()
    urls = db.scalars(select(UrlAnalysis)).all()
    model_ver = db.scalar(select(ModelVersion).where(ModelVersion.is_active.is_(True)))
    eval_report = get_ml_evaluation_report()

    role_counts = Counter(u.role for u in users if u.deleted_at is None)
    report_status = Counter(r.status for r in reports)
    analysis_cats = Counter(a.predicted_category for a in analyses)

    now = utc_now()
    weekly_trend = []
    for offset in range(6, -1, -1):
        day_dt = (now - timedelta(days=offset)).date()
        day_analyses = [a for a in analyses if a.created_at.date() == day_dt]
        day_reports = [r for r in reports if r.created_at.date() == day_dt]
        weekly_trend.append(
            {
                "day": day_dt.strftime("%a"),
                "analyses": len(day_analyses),
                "concerns": sum(
                    1 for a in day_analyses if a.risk_level in {"medium", "high", "urgent_human_review"}
                ),
                "reports": len(day_reports),
            }
        )

    monthly_trend = []
    for week_idx in range(3, -1, -1):
        end_dt = now - timedelta(days=week_idx * 7)
        start_dt = end_dt - timedelta(days=7)
        w_analyses = [
            a
            for a in analyses
            if start_dt.date() < a.created_at.date() <= end_dt.date()
        ]
        w_reports = [
            r
            for r in reports
            if start_dt.date() < r.created_at.date() <= end_dt.date()
        ]
        monthly_trend.append(
            {
                "week": f"W-{week_idx}" if week_idx > 0 else "This week",
                "analyses": len(w_analyses),
                "reports": len(w_reports),
            }
        )

    return {
        "system_health": "healthy",
        "user_counts": dict(role_counts),
        "total_text_analyses": len(analyses),
        "total_url_analyses": len(urls),
        "total_reports": len(reports),
        "report_status_breakdown": [
            {"status": k.replace("_", " "), "count": v} for k, v in report_status.items()
        ],
        "detection_category_breakdown": [
            {"category": k.replace("_", " "), "count": v} for k, v in analysis_cats.items()
        ],
        "weekly_trend": weekly_trend,
        "monthly_trend": monthly_trend,
        "active_model": {
            "version_tag": model_ver.version_tag if model_ver else eval_report.get("active_model_name"),
            "model_type": model_ver.model_type if model_ver else eval_report.get("active_model_type"),
            "metrics": eval_report.get("active_metrics", model_ver.metrics_json if model_ver else {}),
            "model_comparison": eval_report.get("model_comparison", {}),
            "dataset_disclaimer": eval_report.get("dataset_disclaimer", ""),
        },
        "privacy_note": "Analytics use aggregated metadata only. No raw child messages are exposed.",
    }


@router.get("/users")
def list_users(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.scalars(select(User).order_by(User.created_at.desc()).limit(200)).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "age_group": u.age_group,
            "user_segment": u.user_segment,
            "accessibility_mode": u.accessibility_mode,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.patch("/users/{user_id}")
def update_user_admin(
    user_id: str,
    payload: AdminUserUpdateRequest,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.id == admin.id and payload.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot deactivate their own active session.",
        )
    if payload.is_active is not None:
        target.is_active = payload.is_active
    if payload.role is not None:
        target.role = payload.role
    record_audit_log(
        db,
        actor_id=admin.id,
        action="admin_updated_user",
        resource_type="user",
        resource_id=target.id,
        request=request,
        metadata={"is_active": target.is_active, "role": target.role},
    )
    db.commit()
    return {"id": target.id, "is_active": target.is_active, "role": target.role}


@router.get("/schools")
def list_schools(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    schools = db.scalars(select(School).order_by(School.name.asc())).all()
    return [
        {"id": s.id, "name": s.name, "code": s.code, "district": s.district, "is_active": s.is_active}
        for s in schools
    ]


@router.post("/schools", status_code=status.HTTP_201_CREATED)
def create_school(
    payload: SchoolCreateRequest,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    code = payload.code.strip().upper()
    if db.scalar(select(School).where(School.code == code)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="School code already exists.")
    school = School(name=payload.name.strip(), code=code, district=payload.district)
    db.add(school)
    db.flush()
    record_audit_log(
        db,
        actor_id=admin.id,
        action="school_created",
        resource_type="school",
        resource_id=school.id,
        request=request,
        metadata={"code": code},
    )
    db.commit()
    return {"id": school.id, "name": school.name, "code": school.code, "district": school.district, "is_active": school.is_active}


@router.patch("/schools/{school_id}")
def toggle_school_active(
    school_id: str,
    is_active: bool,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    school = db.get(School, school_id)
    if not school:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="School not found.")
    school.is_active = is_active
    record_audit_log(
        db,
        actor_id=admin.id,
        action="school_updated",
        resource_type="school",
        resource_id=school.id,
        request=request,
        metadata={"is_active": is_active},
    )
    db.commit()
    return {"id": school.id, "is_active": school.is_active}


@router.get("/assignments")
def list_teacher_assignments(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    rows = db.scalars(select(TeacherAssignment)).all()
    return [
        {
            "id": a.id,
            "teacher_id": a.teacher_id,
            "student_id": a.student_id,
            "school_id": a.school_id,
            "group_name": a.group_name,
            "is_active": a.is_active,
        }
        for a in rows
    ]


@router.post("/assignments", status_code=status.HTTP_201_CREATED)
def create_teacher_assignment(
    payload: TeacherAssignmentCreateRequest,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    teacher = db.get(User, payload.teacher_id)
    student = db.get(User, payload.student_id)
    school = db.get(School, payload.school_id)
    if not teacher or teacher.role != "teacher":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid teacher user required.")
    if not student or student.role not in {"child", "teen"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid student user required.")
    if not school:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid school required.")

    group_clean = payload.group_name.strip()
    existing = db.scalar(
        select(TeacherAssignment).where(
            TeacherAssignment.teacher_id == teacher.id,
            TeacherAssignment.student_id == student.id,
            TeacherAssignment.group_name == group_clean,
        )
    )
    if existing:
        if existing.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This teacher-student group assignment already exists.",
            )
        existing.is_active = True
        existing.school_id = school.id
        existing.authorized_by = admin.id
        assign = existing
    else:
        assign = TeacherAssignment(
            teacher_id=teacher.id,
            student_id=student.id,
            school_id=school.id,
            group_name=group_clean,
            authorized_by=admin.id,
            is_active=True,
        )
        db.add(assign)
        db.flush()
    record_audit_log(
        db,
        actor_id=admin.id,
        action="teacher_assignment_created",
        resource_type="teacher_assignment",
        resource_id=assign.id,
        request=request,
        metadata={"group_name": assign.group_name},
    )
    db.commit()
    return {"id": assign.id, "group_name": assign.group_name, "is_active": assign.is_active}


@router.patch("/assignments/{assignment_id}")
def toggle_assignment_active(
    assignment_id: str,
    is_active: bool,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    assign = db.get(TeacherAssignment, assignment_id)
    if not assign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found.")
    assign.is_active = is_active
    record_audit_log(
        db,
        actor_id=admin.id,
        action="teacher_assignment_updated",
        resource_type="teacher_assignment",
        resource_id=assign.id,
        request=request,
        metadata={"is_active": is_active},
    )
    db.commit()
    return {"id": assign.id, "is_active": assign.is_active}


@router.get("/audit-logs")
def get_audit_logs(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    logs = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100)).all()
    return [
        {
            "id": l.id,
            "actor_id": l.actor_id,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "ip_address_masked": l.ip_address_masked,
            "metadata": l.metadata_json,
            "created_at": l.created_at,
        }
        for l in logs
    ]


@router.post("/retention/purge")
def purge_expired_reports(
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    """Archive expired safety reports and remove stored attachment files past retention."""
    settings = get_settings()
    now = utc_now()
    expired = db.scalars(
        select(SafetyReport).where(
            SafetyReport.retention_expires_at.is_not(None),
            SafetyReport.retention_expires_at < now,
            SafetyReport.status != "archived",
        )
    ).all()

    storage_dir = Path(settings.ATTACHMENT_STORAGE_DIR).resolve()
    purged_attachments = 0
    for report in expired:
        for att in list(report.attachments):
            file_path = (storage_dir / att.storage_key).resolve()
            if file_path.is_relative_to(storage_dir) and file_path.exists():
                file_path.unlink(missing_ok=True)
            db.delete(att)
            purged_attachments += 1
        report.status = "archived"
        report.description = None

    record_audit_log(
        db,
        actor_id=admin.id,
        action="retention_purge_executed",
        resource_type="safety_report",
        request=request,
        metadata={"archived_reports": len(expired), "purged_attachments": purged_attachments},
    )
    db.commit()
    return {"archived_reports": len(expired), "purged_attachments": purged_attachments}
