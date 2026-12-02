"""Teacher dashboard strictly scoped to assigned students and school groups."""

from collections import Counter
from datetime import timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import utc_now
from app.database.session import get_db
from app.models.safety import SafetyReport
from app.models.user import ChildProfile, TeacherAssignment, User
from app.security.dependencies import require_roles

router = APIRouter(prefix="/teacher", tags=["Teacher Dashboard"])


@router.get("/dashboard")
def get_teacher_dashboard(
    teacher: User = Depends(require_roles("teacher")),
    db: Session = Depends(get_db),
):
    assignments = db.scalars(
        select(TeacherAssignment).where(
            TeacherAssignment.teacher_id == teacher.id,
            TeacherAssignment.is_active.is_(True),
        )
    ).all()

    student_ids = sorted({a.student_id for a in assignments})
    groups = sorted({a.group_name for a in assignments})

    reports = []
    if student_ids:
        reports = db.scalars(
            select(SafetyReport)
            .where(SafetyReport.reporter_id.in_(student_ids))
            .order_by(SafetyReport.created_at.desc())
        ).all()

    status_counts = Counter(r.status for r in reports)
    category_counts = Counter(r.category for r in reports)

    now = utc_now()
    weekly_trend = []
    for offset in range(6, -1, -1):
        day_dt = (now - timedelta(days=offset)).date()
        weekly_trend.append(
            {
                "day": day_dt.strftime("%a"),
                "reports": sum(1 for r in reports if r.created_at.date() == day_dt),
            }
        )

    student_summaries = []
    for sid in student_ids:
        cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == sid))
        grp = next((a.group_name for a in assignments if a.student_id == sid), "Assigned Group")
        student_summaries.append(
            {
                "student_id": sid,
                "display_alias": cp.display_alias if cp else "Student",
                "group_name": grp,
                "report_count": sum(1 for r in reports if r.reporter_id == sid),
            }
        )

    return {
        "assigned_groups": groups,
        "assigned_student_count": len(student_ids),
        "students": student_summaries,
        "total_reports": len(reports),
        "open_reports": status_counts["submitted"] + status_counts["under_review"],
        "status_breakdown": [{"status": k.replace("_", " "), "count": v} for k, v in status_counts.items()],
        "category_breakdown": [{"category": k.replace("_", " "), "count": v} for k, v in category_counts.items()],
        "weekly_trend": weekly_trend,
        "educational_resources": [
            {
                "title": "Classroom Guide: Responding Calmly to Cyberbullying Disclosures",
                "summary": "Listen without blame, document submitted reports, and coordinate with guardians and counselors.",
            },
            {
                "title": "Teaching Phishing & Link Literacy to Students",
                "summary": "Explain why HTTPS does not guarantee trustworthiness and how lookalike domains trick students.",
            },
        ],
    }
