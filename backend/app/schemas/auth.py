"""Authentication, registration, profile, and password reset schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field

UserRoleLiteral = Literal[
    "child",
    "teen",
    "young_adult",
    "adult",
    "senior",
    "parent",
    "teacher",
    "professional",
]

AgeGroupLiteral = Literal[
    "7_10",
    "7_12",
    "11_13",
    "13_17",
    "14_17",
    "18_25",
    "26_59",
    "60_plus",
    "adult",
]


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    role: UserRoleLiteral
    age_group: AgeGroupLiteral | None = None
    display_alias: str | None = Field(default=None, max_length=80)
    school_code: str | None = Field(default=None, max_length=64)
    accessibility_mode: bool | None = None
    privacy_accepted: bool


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10)


class LogoutRequest(BaseModel):
    refresh_token: str | None = None


class PasswordResetRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=10)
    new_password: str = Field(min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    display_alias: str | None = Field(default=None, min_length=2, max_length=80)
    age_group: AgeGroupLiteral | None = None
    accessibility_mode: bool | None = None


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    age_group: str | None = None
    user_segment: str = "adult"
    accessibility_mode: bool = False
    is_active: bool
    is_verified: bool
    display_alias: str | None = None
    school_id: str | None = None
    guardian_verified: bool = False
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut
