"""Shared pytest fixtures for KidShield backend API and security tests."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.database.base import Base  # noqa: E402
from app.database.seed import seed_initial_data  # noqa: E402
from app.database.session import get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models.user import User  # noqa: E402
from app.security.passwords import hash_password  # noqa: E402


@pytest.fixture()
def test_env(tmp_path: Path, monkeypatch):
    db_path = tmp_path / "test_kidshield.db"
    storage_dir = tmp_path / "attachments"
    storage_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path.as_posix()}")
    monkeypatch.setenv("ATTACHMENT_STORAGE_DIR", str(storage_dir))
    get_settings.cache_clear()

    engine = create_engine(
        f"sqlite:///{db_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_initial_data(db)
        # Create one seeded admin for admin/teacher-assignment tests
        db.add(
            User(
                email="admin@kidshield.local",
                full_name="Platform Admin",
                password_hash=hash_password("AdminPass123"),
                role="admin",
                is_active=True,
                is_verified=True,
            )
        )
        db.commit()

    app = create_app()
    app.state.limiter.enabled = False

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, TestingSessionLocal, app

    get_settings.cache_clear()
