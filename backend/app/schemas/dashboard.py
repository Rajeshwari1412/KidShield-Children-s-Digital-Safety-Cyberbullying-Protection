"""Schemas for parent/teacher/admin dashboards, learning, and privacy."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class ParentLinkRequest(BaseModel):
    child_email: EmailStr


class ParentLinkVerifyRequest(BaseModel):
    child_email: EmailStr
    verification_code: str = Field(min_length=4, max_length=16)


class ConsentUpdateRequest(BaseModel):
    child_id: str
    consent_type: Literal[
        "guardian_linking",
        "alert_sharing",
        "report_evidence_retention",
        "educational_cohort",
    ]
    granted: bool


class NotificationPrefUpdateRequest(BaseModel):
    in_app_enabled: bool
    email_digest_enabled: bool
    min_alert_level: Literal["informational", "low", "medium", "high", "urgent_human_review"]
    data_retention_days: int = Field(ge=7, le=365)


class QuizSubmitRequest(BaseModel):
    answers: dict[str, int]


class SchoolCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    code: str = Field(min_length=3, max_length=64)
    district: str | None = Field(default=None, max_length=120)


class TeacherAssignmentCreateRequest(BaseModel):
    teacher_id: str
    student_id: str
    school_id: str
    group_name: str = Field(min_length=2, max_length=120)


class AdminUserUpdateRequest(BaseModel):
    is_active: bool | None = None
    role: Literal[
        "child",
        "teen",
        "young_adult",
        "adult",
        "senior",
        "parent",
        "teacher",
        "professional",
        "admin",
    ] | None = None


class PendingLinkOut(BaseModel):
    id: str
    parent_id: str
    parent_name: str
    parent_email: str
    status: str
    created_at: datetime
