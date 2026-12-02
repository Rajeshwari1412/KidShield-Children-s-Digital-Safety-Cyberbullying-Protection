"""Export all SQLAlchemy models so Alembic discovers every table."""

from app.models.user import (
    ChildProfile,
    ParentChildRelationship,
    PasswordResetToken,
    School,
    TeacherAssignment,
    User,
    UserSession,
)
from app.models.safety import (
    ModelVersion,
    ReportAttachment,
    SafetyAlert,
    SafetyAnalysis,
    SafetyAssistantLog,
    SafetyReport,
    UrlAnalysis,
)
from app.models.governance import (
    AuditLog,
    ConsentRecord,
    LearningModule,
    NotificationPreference,
    QuizQuestion,
    QuizResult,
)

__all__ = [
    "User",
    "UserSession",
    "PasswordResetToken",
    "School",
    "ChildProfile",
    "ParentChildRelationship",
    "TeacherAssignment",
    "ModelVersion",
    "SafetyAnalysis",
    "SafetyAssistantLog",
    "UrlAnalysis",
    "SafetyReport",
    "ReportAttachment",
    "SafetyAlert",
    "LearningModule",
    "QuizQuestion",
    "QuizResult",
    "ConsentRecord",
    "NotificationPreference",
    "AuditLog",
]
