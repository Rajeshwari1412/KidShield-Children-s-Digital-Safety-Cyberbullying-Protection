"""FastAPI application entrypoint with security headers, CORS, rate limiting, and health probes."""

from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.database.base import Base
from app.database.seed import seed_initial_data
from app.database.session import SessionLocal, engine
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    if (
        settings.ENVIRONMENT == "production"
        and settings.JWT_SECRET_KEY.startswith("kidshield-dev-only-secret")
    ):
        raise RuntimeError("JWT_SECRET_KEY must be overridden with a strong secret in production.")
    if settings.ENVIRONMENT == "development":
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            seed_initial_data(db)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="KidShield API",
        version="1.0.0",
        description="Privacy-preserving digital safety and cyberbullying protection platform.",
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/", tags=["System"])
    def root():
        return {
            "service": "KidShield API",
            "status": "ok",
            "docs": "/docs",
            "health": "/health",
            "api_base": "/api/v1",
        }

    @app.get("/health", tags=["System"])
    def health_check():
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        return {"status": "ok", "service": "kidshield-api"}

    return app


app = create_app()
