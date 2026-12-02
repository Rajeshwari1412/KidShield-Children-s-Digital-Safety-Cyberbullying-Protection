"""Append-only audit logging with IP masking and secret scrubbing."""

from __future__ import annotations

from fastapi import Request
from sqlalchemy.orm import Session
from app.models.governance import AuditLog


SENSITIVE_KEYS = {"password", "token", "secret", "raw_text", "message", "authorization"}


def mask_ip(ip: str | None) -> str | None:
    if not ip:
        return None
    if "." in ip:
        parts = ip.split(".")
        if len(parts) == 4:
            return f"{parts[0]}.{parts[1]}.{parts[2]}.0"
    if ":" in ip:
        parts = ip.split(":")
        return ":".join(parts[:3]) + "::"
    return "masked"


def scrub_metadata(meta: dict | None) -> dict:
    if not meta:
        return {}
    cleaned = {}
    for k, v in meta.items():
        if any(s in k.lower() for s in SENSITIVE_KEYS):
            cleaned[k] = "[REDACTED]"
        else:
            cleaned[k] = v
    return cleaned


def record_audit_log(
    db: Session,
    *,
    actor_id: str | None,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    request: Request | None = None,
    metadata: dict | None = None,
) -> None:
    ip = request.client.host if request and request.client else None
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address_masked=mask_ip(ip),
        metadata_json=scrub_metadata(metadata),
    )
    db.add(entry)
