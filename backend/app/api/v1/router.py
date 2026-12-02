"""API v1 router aggregating all module endpoints."""

from fastapi import APIRouter

from app.api.v1 import (
    admin,
    analyze,
    assistant,
    auth,
    dashboard,
    learning,
    parent,
    privacy,
    reports,
    teacher,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(analyze.router)
api_router.include_router(assistant.router)
api_router.include_router(reports.router)
api_router.include_router(learning.router)
api_router.include_router(parent.router)
api_router.include_router(teacher.router)
api_router.include_router(privacy.router)
api_router.include_router(admin.router)
