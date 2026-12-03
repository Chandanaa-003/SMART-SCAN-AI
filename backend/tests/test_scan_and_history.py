"""API tests for barcode scanning and scan history endpoints."""

from fastapi.testclient import TestClient

from app.services.openfoodfacts_service import (
    ExternalServiceError,
    ExternalServiceTimeoutError,
    ProductNotFoundError,
    normalize_openfoodfacts_product,
)


def _auth_headers(client: TestClient, email: str = "asha@example.com") -> dict[str, str]:
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Asha Rao",
            "email": email,
            "password": "StrongPassword123!",
        },
    )
    res = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPassword123!"},
    )
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_scan_barcode_confirmed_allergen_and_history_ownership(
    client: TestClient, monkeypatch
) -> None:
    headers_a = _auth_headers(client, email="usera@example.com")
    headers_b = _auth_headers(client, email="userb@example.com")

    # Configure User A with peanut allergy and diabetes
    client.put("/api/profile", headers=headers_a, json={"conditions": ["diabetes"]})
    client.post(
        "/api/profile/allergies",
        headers=headers_a,
        json={"allergen_name": "Peanuts", "severity": "severe"},
    )

    sample_product = normalize_openfoodfacts_product(
        "8901234567890",
        {
            "product_name": "Healthy Peanut Bar",
            "brands": "NutriCo",
            "ingredients_text": "Roasted peanuts, oats, chicory root fibre.",
            "allergens_tags": ["en:peanuts"],
            "nutriments": {
                "energy-kcal_100g": 420,
                "sugars_100g": 4.0,
                "carbohydrates_100g": 20.0,
                "fiber_100g": 8.0,
                "saturated-fat_100g": 1.4,
                "proteins_100g": 15.0,
                "sodium_100g": 0.1,
                "sodium_unit": "g",
            },
        },
    )

    async def mock_fetch(_: str):
        return sample_product

    monkeypatch.setattr("app.routes.scan.fetch_product_by_barcode", mock_fetch)

    scan_res = client.post(
        "/api/scan/barcode",
        headers=headers_a,
        json={"barcode": "8901234567890"},
    )
    assert scan_res.status_code == 200
    report = scan_res.json()
    assert report["product"]["product_name"] == "Healthy Peanut Bar"
    assert report["allergen_analysis"]["status"] == "confirmed_match"
    # Even though nutrition score is high, confirmed allergen forces potential_risk!
    assert report["health_score"]["score"] >= 75
    assert report["overall_category"] == "potential_risk"
    assert report["health_score"]["is_medical_assessment"] is False

    scan_id = report["scan_id"]

    # History list for User A
    hist_res = client.get("/api/history?limit=10&offset=0", headers=headers_a)
    assert hist_res.status_code == 200
    assert hist_res.json()["total"] == 1
    assert hist_res.json()["items"][0]["scan_id"] == scan_id

    # User A can fetch detail
    detail_res = client.get(f"/api/history/{scan_id}", headers=headers_a)
    assert detail_res.status_code == 200
    assert detail_res.json()["scan_id"] == scan_id

    # User B cannot view or delete User A's scan
    assert client.get(f"/api/history/{scan_id}", headers=headers_b).status_code == 404
    assert client.delete(f"/api/history/{scan_id}", headers=headers_b).status_code == 404

    # User A deletes own scan
    assert client.delete(f"/api/history/{scan_id}", headers=headers_a).status_code == 204
    assert client.get(f"/api/history/{scan_id}", headers=headers_a).status_code == 404


def test_scan_barcode_error_mappings_and_unauthenticated(
    client: TestClient, monkeypatch
) -> None:
    assert client.post("/api/scan/barcode", json={"barcode": "12345678"}).status_code == 401
    assert client.get("/api/history").status_code == 401

    headers = _auth_headers(client)

    async def mock_not_found(_: str):
        raise ProductNotFoundError("Not found")

    monkeypatch.setattr("app.routes.scan.fetch_product_by_barcode", mock_not_found)
    assert (
        client.post("/api/scan/barcode", headers=headers, json={"barcode": "12345678"}).status_code
        == 404
    )

    async def mock_timeout(_: str):
        raise ExternalServiceTimeoutError("Timed out")

    monkeypatch.setattr("app.routes.scan.fetch_product_by_barcode", mock_timeout)
    assert (
        client.post("/api/scan/barcode", headers=headers, json={"barcode": "12345678"}).status_code
        == 504
    )

    async def mock_network(_: str):
        raise ExternalServiceError("Network down")

    monkeypatch.setattr("app.routes.scan.fetch_product_by_barcode", mock_network)
    assert (
        client.post("/api/scan/barcode", headers=headers, json={"barcode": "12345678"}).status_code
        == 502
    )
