"""Tests for health check and authentication endpoints."""

from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data


def test_register_user_success(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha Rao",
            "email": "asha@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["full_name"] == "Asha Rao"
    assert data["email"] == "asha@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "hashed_password" not in data
    assert "password" not in data


def test_register_duplicate_email_rejected(client: TestClient) -> None:
    payload = {
        "full_name": "Asha Rao",
        "email": "asha@example.com",
        "password": "StrongPassword123!",
    }
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    duplicate = client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha Duplicate",
            "email": "ASHA@example.com",
            "password": "AnotherPassword123!",
        },
    )
    assert duplicate.status_code == 409


def test_register_invalid_inputs_rejected(client: TestClient) -> None:
    bad_email = client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha",
            "email": "not-an-email",
            "password": "StrongPassword123!",
        },
    )
    assert bad_email.status_code == 422

    short_password = client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha",
            "email": "asha@example.com",
            "password": "short",
        },
    )
    assert short_password.status_code == 422


def test_login_success_and_me_endpoint(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha Rao",
            "email": "asha@example.com",
            "password": "StrongPassword123!",
        },
    )

    login_res = client.post(
        "/api/auth/login",
        json={
            "email": "asha@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert token_data["token_type"] == "bearer"
    assert "access_token" in token_data
    assert token_data["user"]["email"] == "asha@example.com"
    assert "hashed_password" not in token_data["user"]

    me_res = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["email"] == "asha@example.com"
    assert me_data["full_name"] == "Asha Rao"
    assert "hashed_password" not in me_data


def test_login_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha Rao",
            "email": "asha@example.com",
            "password": "StrongPassword123!",
        },
    )

    wrong_password = client.post(
        "/api/auth/login",
        json={
            "email": "asha@example.com",
            "password": "WrongPassword999!",
        },
    )
    assert wrong_password.status_code == 401

    unknown_email = client.post(
        "/api/auth/login",
        json={
            "email": "nobody@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert unknown_email.status_code == 401


def test_protected_me_endpoint_rejects_missing_and_invalid_tokens(
    client: TestClient,
) -> None:
    missing = client.get("/api/auth/me")
    assert missing.status_code == 401

    invalid = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer not.a.valid.jwt"},
    )
    assert invalid.status_code == 401
