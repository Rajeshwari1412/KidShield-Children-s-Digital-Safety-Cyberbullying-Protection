"""Authentication, registration, session management, password reset, and account lifecycle."""

from datetime import timedelta
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.database.base import utc_now
from app.database.session import get_db
from app.models.governance import ConsentRecord, NotificationPreference
from app.models.user import ChildProfile, PasswordResetToken, School, User, UserSession
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from app.security.audit import record_audit_log
from app.security.dependencies import get_current_user
from app.security.passwords import hash_password, validate_password_strength, verify_password
from app.security.tokens import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_opaque_token,
    sha256_hex,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_out(user: User, db: Session) -> UserOut:
    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == user.id))
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        is_verified=user.is_verified,
        age_group=cp.age_group if cp else ("adult" if user.role != "child" else "11_13"),
        display_alias=cp.display_alias if cp else None,
        school_id=cp.school_id if cp else None,
        guardian_verified=cp.guardian_verified if cp else False,
        created_at=user.created_at,
    )


def _issue_session_tokens(user: User, db: Session, request: Request) -> TokenResponse:
    settings = get_settings()
    raw_refresh_seed = generate_opaque_token(24)
    session = UserSession(
        user_id=user.id,
        refresh_token_hash=sha256_hex(raw_refresh_seed),
        expires_at=utc_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=(request.headers.get("user-agent") or "")[:255],
    )
    db.add(session)
    db.flush()

    refresh_token = create_refresh_token(user.id, session.id)
    session.refresh_token_hash = sha256_hex(refresh_token)
    access_token = create_access_token(user.id, user.role)
    db.commit()
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=_to_user_out(user, db),
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("15/minute")
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    if not payload.privacy_accepted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must accept the KidShield Privacy & Safeguarding Notice to register.",
        )

    pw_err = validate_password_strength(payload.password)
    if pw_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=pw_err)

    normalized_email = payload.email.lower().strip()
    if db.scalar(select(User).where(User.email == normalized_email)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    school_id = None
    if payload.school_code:
        school = db.scalar(
            select(School).where(School.code == payload.school_code.strip().upper(), School.is_active.is_(True))
        )
        if not school:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive school code.")
        school_id = school.id

    user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    db.flush()

    if payload.role == "child":
        alias = (payload.display_alias or payload.full_name.split()[0]).strip()[:80]
        age_grp = payload.age_group if payload.age_group in {"7_10", "11_13", "14_17"} else "11_13"
        db.add(
            ChildProfile(
                user_id=user.id,
                display_alias=alias,
                age_group=age_grp,
                school_id=school_id,
                guardian_verified=False,
            )
        )
        db.add(
            ConsentRecord(
                child_id=user.id,
                guardian_id=None,
                consent_type="report_evidence_retention",
                granted=True,
                policy_version="1.0",
                granted_at=utc_now(),
            )
        )

    db.add(NotificationPreference(user_id=user.id))
    record_audit_log(
        db,
        actor_id=user.id,
        action="user_registered",
        resource_type="user",
        resource_id=user.id,
        request=request,
        metadata={"role": user.role},
    )
    return _issue_session_tokens(user, db, request)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("15/minute")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower().strip()
    user = db.scalar(select(User).where(User.email == normalized_email))
    if not user or not verify_password(payload.password, user.password_hash):
        record_audit_log(
            db,
            actor_id=user.id if user else None,
            action="login_failed",
            resource_type="user",
            request=request,
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active or user.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is deactivated. Contact support or an administrator.",
        )

    record_audit_log(
        db,
        actor_id=user.id,
        action="user_logged_in",
        resource_type="user",
        resource_id=user.id,
        request=request,
    )
    return _issue_session_tokens(user, db, request)


@router.post("/refresh", response_model=TokenResponse)
def refresh_session(payload: RefreshRequest, request: Request, db: Session = Depends(get_db)):
    settings = get_settings()
    try:
        claims = decode_token(payload.refresh_token, expected_type="refresh")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

    session_id = claims.get("sid")
    session = db.get(UserSession, session_id)
    now = utc_now()
    if (
        not session
        or session.revoked_at is not None
        or session.refresh_token_hash != sha256_hex(payload.refresh_token)
        or session.expires_at.replace(tzinfo=now.tzinfo) < now
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or revoked.")

    user = db.get(User, session.user_id)
    if not user or not user.is_active or user.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account unavailable.")

    new_refresh = create_refresh_token(user.id, session.id)
    session.refresh_token_hash = sha256_hex(new_refresh)
    session.expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db.commit()
    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=new_refresh,
        user=_to_user_out(user, db),
    )


@router.post("/logout")
def logout(
    payload: LogoutRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = utc_now()
    if payload.refresh_token:
        token_hash = sha256_hex(payload.refresh_token)
        session = db.scalar(
            select(UserSession).where(
                UserSession.user_id == current_user.id,
                UserSession.refresh_token_hash == token_hash,
            )
        )
        if session and session.revoked_at is None:
            session.revoked_at = now
    else:
        db.execute(
            update(UserSession)
            .where(UserSession.user_id == current_user.id, UserSession.revoked_at.is_(None))
            .values(revoked_at=now)
        )
    record_audit_log(
        db,
        actor_id=current_user.id,
        action="user_logged_out",
        resource_type="user",
        resource_id=current_user.id,
        request=request,
    )
    db.commit()
    return {"message": "Logged out safely."}


@router.post("/password-reset/request")
@limiter.limit("10/minute")
def request_password_reset(
    payload: PasswordResetRequest, request: Request, db: Session = Depends(get_db)
):
    settings = get_settings()
    user = db.scalar(select(User).where(User.email == payload.email.lower().strip()))
    preview = None
    if user and user.is_active and user.deleted_at is None:
        raw_token = generate_opaque_token(24)
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=sha256_hex(raw_token),
                expires_at=utc_now() + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES),
            )
        )
        record_audit_log(
            db,
            actor_id=user.id,
            action="password_reset_requested",
            resource_type="user",
            resource_id=user.id,
            request=request,
        )
        db.commit()
        if settings.ENVIRONMENT in {"development", "test"}:
            preview = raw_token

    resp = {
        "message": "If an active account matches that email, a password reset token has been generated."
    }
    if preview:
        resp["reset_token_preview"] = preview
    return resp


@router.post("/password-reset/confirm")
def confirm_password_reset(
    payload: PasswordResetConfirm, request: Request, db: Session = Depends(get_db)
):
    pw_err = validate_password_strength(payload.new_password)
    if pw_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=pw_err)

    now = utc_now()
    rec = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == sha256_hex(payload.token.strip())
        )
    )
    if (
        not rec
        or rec.used_at is not None
        or rec.expires_at.replace(tzinfo=now.tzinfo) < now
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")

    user = db.get(User, rec.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account unavailable.")

    user.password_hash = hash_password(payload.new_password)
    rec.used_at = now
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    record_audit_log(
        db,
        actor_id=user.id,
        action="password_reset_completed",
        resource_type="user",
        resource_id=user.id,
        request=request,
    )
    db.commit()
    return {"message": "Password updated successfully."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _to_user_out(current_user, db)


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name:
        current_user.full_name = payload.full_name.strip()
    if current_user.role == "child":
        cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == current_user.id))
        if cp:
            if payload.display_alias:
                cp.display_alias = payload.display_alias.strip()
            if payload.age_group:
                cp.age_group = payload.age_group
    db.commit()
    db.refresh(current_user)
    return _to_user_out(current_user, db)


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    pw_err = validate_password_strength(payload.new_password)
    if pw_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=pw_err)
    current_user.password_hash = hash_password(payload.new_password)
    record_audit_log(
        db,
        actor_id=current_user.id,
        action="password_changed",
        resource_type="user",
        resource_id=current_user.id,
        request=request,
    )
    db.commit()
    return {"message": "Password changed successfully."}


@router.post("/me/deactivate")
def deactivate_me(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = utc_now()
    current_user.is_active = False
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == current_user.id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        action="account_deactivated",
        resource_type="user",
        resource_id=current_user.id,
        request=request,
    )
    db.commit()
    return {"message": "Account deactivated."}


@router.delete("/me")
def delete_me(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Privacy-preserving account deletion workflow (anonymizes PII and revokes sessions)."""
    now = utc_now()
    current_user.is_active = False
    current_user.deleted_at = now
    current_user.email = f"deleted_{current_user.id}@deleted.kidshield.local"
    current_user.full_name = "Deleted User"
    cp = db.scalar(select(ChildProfile).where(ChildProfile.user_id == current_user.id))
    if cp:
        cp.display_alias = "DeletedUser"
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == current_user.id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    record_audit_log(
        db,
        actor_id=current_user.id,
        action="account_deleted",
        resource_type="user",
        resource_id=current_user.id,
        request=request,
    )
    db.commit()
    return {"message": "Account deleted and personal identifiers anonymized."}
