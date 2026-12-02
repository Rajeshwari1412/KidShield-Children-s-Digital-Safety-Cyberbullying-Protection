"""Safety analysis, URL analysis, safety reporting, attachments, and alert models."""

from __future__ import annotations

from datetime import datetime
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin, new_uuid


class ModelVersion(TimestampMixin, Base):
    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    model_name: Mapped[str] = mapped_column(String(120), nullable=False)
    version_tag: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    model_type: Mapped[str] = mapped_column(String(64), nullable=False)
    metrics_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SafetyAnalysis(TimestampMixin, Base):
    """Minimized metadata for text safety checks (no raw child message stored)."""

    __tablename__ = "safety_analysis"
    __table_args__ = (
        CheckConstraint(
            "risk_level IN ('safe', 'low', 'medium', 'high', 'urgent_human_review')",
            name="ck_safety_analysis_risk",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    model_version_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True
    )
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    predicted_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    risk_level: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    explanation_age_group: Mapped[str] = mapped_column(String(16), default="11_13", nullable=False)
    indicators_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    is_uncertain: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class UrlAnalysis(TimestampMixin, Base):
    """URL safety analysis record with query parameters stripped."""

    __tablename__ = "url_analysis"
    __table_args__ = (
        CheckConstraint(
            "risk_classification IN ('low_risk', 'suspicious', 'high_risk', 'unknown')",
            name="ck_url_risk_class",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    normalized_host: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    scheme: Mapped[str] = mapped_column(String(16), nullable=False)
    sanitized_path_summary: Mapped[str] = mapped_column(String(255), default="/", nullable=False)
    risk_classification: Mapped[str] = mapped_column(String(24), nullable=False, index=True)
    indicators_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    tls_checked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    explanation_text: Mapped[str] = mapped_column(Text, nullable=False)


class SafetyReport(TimestampMixin, Base):
    __tablename__ = "safety_reports"
    __table_args__ = (
        CheckConstraint(
            "status IN ('submitted', 'under_review', 'action_taken', 'resolved', 'archived')",
            name="ck_report_status",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    reference_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    reporter_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    school_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("schools.id", ondelete="SET NULL"), nullable=True, index=True
    )
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    severity_level: Mapped[str] = mapped_column(String(32), default="medium", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="submitted", nullable=False, index=True)
    reviewed_by: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    retention_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    attachments: Mapped[list["ReportAttachment"]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class ReportAttachment(TimestampMixin, Base):
    __tablename__ = "report_attachments"
    __table_args__ = (
        CheckConstraint("byte_size > 0 AND byte_size <= 5242880", name="ck_attachment_size"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    report_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("safety_reports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    byte_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_checksum: Mapped[str] = mapped_column(String(64), nullable=False)

    report: Mapped["SafetyReport"] = relationship(back_populates="attachments")


class SafetyAlert(TimestampMixin, Base):
    __tablename__ = "safety_alerts"
    __table_args__ = (
        CheckConstraint(
            "alert_level IN ('informational', 'low', 'medium', 'high', 'urgent_human_review')",
            name="ck_alert_level",
        ),
        CheckConstraint(
            "origin_type IN ('ai_generated', 'human_reviewed')",
            name="ck_alert_origin",
        ),
        CheckConstraint(
            "status IN ('unread', 'acknowledged', 'escalated', 'resolved')",
            name="ck_alert_status",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recipient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)
    source_id: Mapped[str] = mapped_column(String(36), nullable=False)
    alert_level: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    origin_type: Mapped[str] = mapped_column(String(24), default="ai_generated", nullable=False)
    summary_message: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="unread", nullable=False, index=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SafetyAssistantLog(TimestampMixin, Base):
    """Privacy-minimized log for AI Safety Assistant interactions (no raw text or credentials stored)."""

    __tablename__ = "safety_assistant_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    topic_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    risk_level: Mapped[str] = mapped_column(String(32), nullable=False)
    age_group: Mapped[str] = mapped_column(String(16), default="26_59", nullable=False)
    has_embedded_url: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sensitive_redacted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
