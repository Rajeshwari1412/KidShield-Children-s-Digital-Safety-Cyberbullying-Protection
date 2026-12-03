"""Personalized universal safety dashboard endpoint tailored to user age group & segment."""

from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import utc_now
from app.database.session import get_db
from app.models.governance import LearningModule, QuizResult
from app.models.safety import SafetyAnalysis, SafetyAssistantLog, SafetyReport, UrlAnalysis
from app.models.user import User
from app.security.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Personalized Dashboard"])

SEGMENT_TIPS: dict[str, dict[str, str | list[str]]] = {
    "child": {
        "headline": "Your Safe Space Online",
        "subtitle": "Check confusing messages or links calmly and get trusted adult help whenever needed.",
        "tips": [
            "Never share your home address, school name, password, or photos in public chats.",
            "If someone tells you to keep a chat secret from your parents, show a trusted adult right away.",
        ],
    },
    "teen": {
        "headline": "Teen Digital Safety Hub",
        "subtitle": "Spot cyberbullying, manipulation, fake giveaways, and suspicious links before reacting.",
        "tips": [
            "Never approve a UPI PIN or QR code to 'receive' prize money or gaming refunds.",
            "Keep 2FA codes private and never move uncomfortable chats to hidden accounts.",
        ],
    },
    "young_adult": {
        "headline": "Career & Digital Safety Hub",
        "subtitle": "Protect yourself against fake internship/job fees, UPI traps, phishing links, and identity theft.",
        "tips": [
            "Genuine internships and employers never charge registration, starter-kit, or laptop deposits.",
            "Verify recruiter emails on the company's official career portal before sharing Aadhaar/PAN.",
        ],
    },
    "adult": {
        "headline": "Personal Cyber Protection Center",
        "subtitle": "Guard your finances, UPI transactions, OTPs, and family digital accounts.",
        "tips": [
            "Entering a UPI PIN always sends money out—decline unexpected refund or marketplace collect requests.",
            "Verify KYC, parcel, and utility notices in official apps rather than SMS links.",
        ],
    },
    "senior": {
        "headline": "Senior Scam Shield & Calm Support",
        "subtitle": "Clear, simple checks for phone calls, pension/KYC texts, UPI links, and video-call threats.",
        "tips": [
            "Police, CBI, or RBI NEVER conduct 'digital arrests' or ask for bail/fines on video calls.",
            "Never read an OTP aloud or install AnyDesk/TeamViewer for an unsolicited caller.",
        ],
    },
    "professional": {
        "headline": "Workplace & Identity Defense Hub",
        "subtitle": "Detect social engineering, executive impersonation, credential phishing, and payment fraud.",
        "tips": [
            "Always confirm urgent CEO/finance wire or gift-card emails via a known internal phone/chat channel.",
            "Never approve unexpected MFA push notifications on your phone.",
        ],
    },
}


@router.get("/me")
def get_personalized_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = utc_now()
    week_ago = now - timedelta(days=7)

    text_checks = db.scalars(
        select(SafetyAnalysis).where(SafetyAnalysis.user_id == current_user.id)
    ).all()
    url_checks = db.scalars(
        select(UrlAnalysis).where(UrlAnalysis.user_id == current_user.id)
    ).all()
    assistant_logs = db.scalars(
        select(SafetyAssistantLog).where(SafetyAssistantLog.user_id == current_user.id)
    ).all()
    reports = db.scalars(
        select(SafetyReport).where(SafetyReport.reporter_id == current_user.id)
    ).all()

    recent_text = [
        t
        for t in text_checks
        if (
            t.created_at.replace(tzinfo=timezone.utc)
            if t.created_at.tzinfo is None
            else t.created_at
        )
        >= week_ago
    ]
    cat_counts = Counter(
        t.predicted_category for t in text_checks if t.predicted_category != "safe_benign"
    )

    modules = db.scalars(
        select(LearningModule)
        .where(LearningModule.is_published.is_(True))
        .order_by(LearningModule.order_index.asc())
    ).all()
    passed_ids = {
        q.module_id
        for q in db.scalars(
            select(QuizResult).where(QuizResult.user_id == current_user.id, QuizResult.passed.is_(True))
        ).all()
    }

    segment = current_user.user_segment or current_user.role or "adult"
    seg_info = SEGMENT_TIPS.get(segment, SEGMENT_TIPS["adult"])

    return {
        "user_segment": segment,
        "age_group": current_user.age_group,
        "accessibility_mode": current_user.accessibility_mode,
        "headline": seg_info["headline"],
        "subtitle": seg_info["subtitle"],
        "safety_tips": seg_info["tips"],
        "stats": {
            "text_checks_total": len(text_checks),
            "text_checks_7d": len(recent_text),
            "url_checks_total": len(url_checks),
            "assistant_queries_total": len(assistant_logs),
            "reports_total": len(reports),
            "completed_lessons": len(passed_ids),
            "total_lessons": len(modules),
        },
        "category_distribution": [
            {"category": k.replace("_", " "), "count": v} for k, v in cat_counts.items()
        ],
    }
