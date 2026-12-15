import hashlib
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.app import app
from app.core.database import Base, get_db
from app.core.security import verify_password
from app.models.user import User, UserSession


@pytest.fixture
def auth_db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(bind=engine)()
    try:
        yield test_session
    finally:
        test_session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def auth_client(auth_db_session):
    def override_get_db():
        yield auth_db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_register_allows_vite_preflight(auth_client):
    response = auth_client.options(
        "/api/auth/register",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_register_user_with_optional_username(auth_client, auth_db_session):
    response = auth_client.post(
        "/api/auth/register",
        json={"email": " Person@Example.com ", "password": "secure-password"},
    )

    assert response.status_code == 201
    assert response.json()["email"] == "person@example.com"
    assert response.json()["username"] is None
    assert "password_hash" not in response.json()

    user = auth_db_session.query(User).one()
    assert user.email == "person@example.com"
    assert user.password_hash != "secure-password"
    assert verify_password("secure-password", user.password_hash)


def test_register_user_with_username(auth_client):
    response = auth_client.post(
        "/api/auth/register",
        json={
            "email": "person@example.com",
            "password": "secure-password",
            "username": "  person  ",
        },
    )

    assert response.status_code == 201
    assert response.json()["username"] == "person"


def test_register_rejects_duplicate_email(auth_client):
    payload = {"email": "person@example.com", "password": "secure-password"}

    assert auth_client.post("/api/auth/register", json=payload).status_code == 201
    response = auth_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409


def test_login_creates_session_with_hashed_token(auth_client, auth_db_session):
    auth_client.post(
        "/api/auth/register",
        json={"email": "person@example.com", "password": "secure-password"},
    )

    response = auth_client.post(
        "/api/auth/login",
        json={"email": "PERSON@example.com", "password": "secure-password"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "person@example.com"
    assert body["access_token"]

    session = auth_db_session.query(UserSession).one()
    assert session.token_hash == hashlib.sha256(
        body["access_token"].encode("utf-8")
    ).hexdigest()
    assert session.token_hash != body["access_token"]
    assert session.expires_at.replace(tzinfo=timezone.utc) > datetime.now(timezone.utc)


def test_login_rejects_wrong_password_without_creating_session(
    auth_client, auth_db_session
):
    auth_client.post(
        "/api/auth/register",
        json={"email": "person@example.com", "password": "secure-password"},
    )

    response = auth_client.post(
        "/api/auth/login",
        json={"email": "person@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert auth_db_session.query(UserSession).count() == 0


def test_register_requires_email_and_minimum_password_length(auth_client):
    missing_email = auth_client.post(
        "/api/auth/register", json={"password": "secure-password"}
    )
    short_password = auth_client.post(
        "/api/auth/register",
        json={"email": "person@example.com", "password": "short"},
    )

    assert missing_email.status_code == 422
    assert short_password.status_code == 422
