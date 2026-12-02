"""Schemas for text analysis, URL checking, AI safety assistant, safety reporting, and alerts."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.auth import AgeGroupLiteral


class TextAnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    age_group: AgeGroupLiteral | None = None


class TextAnalyzeResponse(BaseModel):
    analysis_id: str
    predicted_category: str
    category_label: str
    risk_level: str
    confidence_score: float
    is_uncertain: bool
    requires_human_review: bool
    context_note: str | None = None
    indicators: list[str]
    explanation: str
    suggested_actions: list[str]
    disclaimer: str
    alert_created: bool = False


class UrlAnalyzeRequest(BaseModel):
    url: str = Field(min_length=3, max_length=2048)


class UrlAnalyzeResponse(BaseModel):
    analysis_id: str
    normalized_host: str
    scheme: str
    risk_classification: str
    indicators: list[str]
    tls_checked: bool
    explanation: str
    recommended_actions: list[str]
    disclaimer: str
    alert_created: bool = False


class AssistantAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=4000)
    age_group: AgeGroupLiteral | None = None
    context_type: Literal[
        "general",
        "upi_payment",
        "job_offer",
        "otp_security",
        "impersonation",
        "cyberbullying",
        "phishing_link",
    ] = "general"


class AssistantUrlFinding(BaseModel):
    normalized_host: str
    risk_classification: str
    indicators: list[str]


class AssistantAskResponse(BaseModel):
    log_id: str
    topic_category: str
    topic_label: str
    risk_level: str
    confidence_score: float
    is_uncertain: bool
    answer: str
    checklist: list[str]
    extracted_urls: list[str]
    url_findings: list[AssistantUrlFinding]
    sensitive_redacted: bool
    disclaimer: str


class AttachmentOut(BaseModel):
    id: str
    original_filename: str
    content_type: str
    byte_size: int


class SafetyReportOut(BaseModel):
    id: str
    reference_number: str
    reporter_id: str
    reporter_alias: str | None = None
    school_id: str | None = None
    category: str
    severity_level: str
    description: str | None = None
    status: str
    review_notes: str | None = None
    attachment_count: int
    attachments: list[AttachmentOut]
    created_at: datetime
    updated_at: datetime


class ReportStatusUpdateRequest(BaseModel):
    status: Literal["submitted", "under_review", "action_taken", "resolved", "archived"]
    review_notes: str | None = Field(default=None, max_length=2000)


class SafetyAlertOut(BaseModel):
    id: str
    child_id: str
    child_alias: str | None = None
    recipient_id: str
    source_type: str
    source_id: str
    alert_level: str
    origin_type: str
    summary_message: str
    status: str
    acknowledged_at: datetime | None = None
    created_at: datetime


class AlertUpdateRequest(BaseModel):
    status: Literal["acknowledged", "escalated", "resolved"]
