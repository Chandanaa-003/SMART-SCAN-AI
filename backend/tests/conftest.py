"""Pytest fixtures with an isolated SQLite test database."""

import os
from collections.abc import Generator

# Configure isolated test environment before importing application modules.
os.environ["SECRET_KEY"] = "test-only-secret-key-not-for-production-use-32bytes"
os.environ["DATABASE_URL"] = "sqlite:///./test_smartscan.db"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.database.session import Base, get_db
from app.main import create_app


@pytest.fixture(scope="session")
def test_engine(tmp_path_factory):
    """Create an isolated SQLite database engine in a temporary directory."""
    db_file = tmp_path_factory.mktemp("data") / "test_smartscan.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    from app.models import health_profile, scan_record, user  # noqa: F401

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def db_session(test_engine) -> Generator[Session, None, None]:
    """Provide a clean database session for each test."""
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Return a FastAPI TestClient wired to the isolated test database."""
    get_settings.cache_clear()
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
