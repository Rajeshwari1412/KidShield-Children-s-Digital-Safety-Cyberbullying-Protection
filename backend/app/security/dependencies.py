"""FastAPI dependencies for authentication and strict role/relationship checks."""

from __future__ import annotations

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import ParentChildRelationship, TeacherAssignment, User
from app.security.tokens import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    try:
        payload = decode_token(credentials.credentials, expected_type="access")
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token",
        )

    user_id = payload.get("sub")
    user = db.get(User, user_id)
    if not user or not user.is_active or user.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive or unavailable",
        )
    return user


def require_roles(*allowed_roles: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this action",
            )
        return user

    return _checker


def has_verified_guardian_access(db: Session, parent_id: str, child_id: str) -> bool:
    stmt = select(ParentChildRelationship).where(
        ParentChildRelationship.parent_id == parent_id,
        ParentChildRelationship.child_id == child_id,
        ParentChildRelationship.status == "verified",
    )
    return db.scalar(stmt) is not None


def has_teacher_student_access(db: Session, teacher_id: str, student_id: str) -> bool:
    stmt = select(TeacherAssignment).where(
        TeacherAssignment.teacher_id == teacher_id,
        TeacherAssignment.student_id == student_id,
        TeacherAssignment.is_active.is_(True),
    )
    return db.scalar(stmt) is not None
