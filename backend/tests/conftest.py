"""Shared test fixtures.

Each test gets a clean in-memory SQLite DB and a fresh fakeredis instance, so
cache and rate-limiter state never leak between tests.
"""
import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import cache
from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture(autouse=True)
def _fresh_state(monkeypatch):
    # Fresh DB
    Base.metadata.create_all(bind=engine)
    # Fresh cache/rate-limiter each test
    fake = fakeredis.FakeStrictRedis(decode_responses=True)
    monkeypatch.setattr(cache, "_client", fake)
    # The redirect's background click-writer opens its own session via
    # SessionLocal; point that at the test DB so writes land where we read.
    monkeypatch.setattr("app.routers.redirect.SessionLocal", TestingSessionLocal)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def auth_headers(client):
    email = "user@example.com"
    client.post("/auth/signup", json={"email": email, "password": "secret123"})
    r = client.post("/auth/login", data={"username": email, "password": "secret123"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
