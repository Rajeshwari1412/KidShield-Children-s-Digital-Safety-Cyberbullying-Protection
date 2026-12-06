"""FastAPI application entrypoint with security headers, CORS, rate limiting, error handlers, and health probes."""

from __future__ import annotations

from contextlib import asynccontextmanager
import logging
from fastapi import Depends, FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.database.base import Base
from app.database.seed import seed_initial_data
from app.database.session import SessionLocal, engine, get_db
import app.models  # noqa: F401

logger = logging.getLogger("kidshield.api")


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
        description="Privacy-preserving universal digital safety and cyber-threat protection platform.",
        lifespan=lifespan,
    )

    app.state.limiter = limiter

    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_handler(_request: Request, _exc: RateLimitExceeded):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Too many requests right now. Please wait a moment and try again."},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, exc: RequestValidationError):
        errors = exc.errors()
        first_msg = "Please check the submitted fields and try again."
        if errors:
            err = errors[0]
            loc = ".".join(str(part) for part in err.get("loc", []) if part != "body")
            msg = err.get("msg", "Invalid input")
            first_msg = f"{loc}: {msg}" if loc else msg
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": first_msg, "errors": errors},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error processing %s %s", request.method, request.url.path, exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An unexpected server error occurred. Please try again shortly."},
        )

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
    def health_check(db: Session = Depends(get_db)):
        db.execute(text("SELECT 1"))
        return {"status": "ok", "service": "kidshield-api", "database": "connected"}

    return app


app = create_app()
