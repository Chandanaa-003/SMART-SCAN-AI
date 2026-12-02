"""Tests for health profile, condition, and allergy management endpoints."""

from fastapi.testclient import TestClient


def _register_and_login(
    client: TestClient,
    email: str = "asha@example.com",
    full_name: str = "Asha Rao",
) -> dict[str, str]:
    """Helper to register a user and return Authorization headers."""
    client.post(
        "/api/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "password": "StrongPassword123!",
        },
    )
    login_res = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_get_empty_profile(client: TestClient) -> None:
    headers = _register_and_login(client)
    res = client.get("/api/profile", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data == {
        "conditions": [],
        "allergies": [],
        "dietary_preferences": [],
        "updated_at": None,
    }


def test_create_and_update_profile_without_dietary_preferences(
    client: TestClient,
) -> None:
    headers = _register_and_login(client)

    # Create profile omitting optional dietary_preferences
    create_res = client.put(
        "/api/profile",
        headers=headers,
        json={"conditions": ["diabetes", "high_blood_pressure"]},
    )
    assert create_res.status_code == 200
    created = create_res.json()
    assert created["conditions"] == ["diabetes", "high_blood_pressure"]
    assert created["dietary_preferences"] == []
    assert created["updated_at"] is not None

    # Update conditions and deduplicate repeated entries
    update_res = client.put(
        "/api/profile",
        headers=headers,
        json={
            "conditions": ["kidney_disease", "diabetes", "kidney_disease"],
            "dietary_preferences": ["vegetarian", "Vegetarian"],
        },
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["conditions"] == ["kidney_disease", "diabetes"]
    assert updated["dietary_preferences"] == ["vegetarian"]

    # Allow clearing conditions to an empty list
    clear_res = client.put(
        "/api/profile",
        headers=headers,
        json={"conditions": []},
    )
    assert clear_res.status_code == 200
    assert clear_res.json()["conditions"] == []


def test_update_profile_rejects_invalid_condition_code(client: TestClient) -> None:
    headers = _register_and_login(client)
    res = client.put(
        "/api/profile",
        headers=headers,
        json={"conditions": ["unknown_condition"]},
    )
    assert res.status_code == 422


def test_add_normalize_duplicate_and_delete_allergy(client: TestClient) -> None:
    headers = _register_and_login(client)

    # Add allergy with extra spaces and mixed case
    add_res = client.post(
        "/api/profile/allergies",
        headers=headers,
        json={"allergen_name": "  Peanut   Butter ", "severity": "severe"},
    )
    assert add_res.status_code == 201
    allergy = add_res.json()
    assert allergy["allergen_name"] == "peanut butter"
    assert allergy["display_name"] == "Peanut Butter"
    assert allergy["severity"] == "severe"

    # Duplicate allergy (different case) must be rejected
    dup_res = client.post(
        "/api/profile/allergies",
        headers=headers,
        json={"allergen_name": "PEANUT BUTTER", "severity": "mild"},
    )
    assert dup_res.status_code == 409

    # Updating profile conditions must not delete allergies
    client.put(
        "/api/profile",
        headers=headers,
        json={"conditions": ["diabetes"]},
    )
    profile_res = client.get("/api/profile", headers=headers)
    assert len(profile_res.json()["allergies"]) == 1

    # Delete own allergy
    del_res = client.delete(
        f"/api/profile/allergies/{allergy['id']}",
        headers=headers,
    )
    assert del_res.status_code == 204

    # Deleting again returns 404
    del_again = client.delete(
        f"/api/profile/allergies/{allergy['id']}",
        headers=headers,
    )
    assert del_again.status_code == 404


def test_user_cannot_delete_another_users_allergy(client: TestClient) -> None:
    user_a_headers = _register_and_login(client, email="usera@example.com")
    user_b_headers = _register_and_login(client, email="userb@example.com")

    add_res = client.post(
        "/api/profile/allergies",
        headers=user_a_headers,
        json={"allergen_name": "Shellfish", "severity": "severe"},
    )
    allergy_id = add_res.json()["id"]

    # User B attempts to delete User A's allergy
    del_res = client.delete(
        f"/api/profile/allergies/{allergy_id}",
        headers=user_b_headers,
    )
    assert del_res.status_code == 404

    # Verify User A still has the allergy
    profile_a = client.get("/api/profile", headers=user_a_headers)
    assert len(profile_a.json()["allergies"]) == 1


def test_unauthenticated_access_rejected(client: TestClient) -> None:
    assert client.get("/api/profile").status_code == 401
    assert client.put("/api/profile", json={"conditions": []}).status_code == 401
    assert (
        client.post(
            "/api/profile/allergies",
            json={"allergen_name": "Milk", "severity": "mild"},
        ).status_code
        == 401
    )
    assert client.delete("/api/profile/allergies/1").status_code == 401
