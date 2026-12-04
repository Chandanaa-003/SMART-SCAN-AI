"""Tests for in-memory expiry-date OCR parsing, validation, and endpoint."""

from datetime import date, timedelta
import cv2
from fastapi.testclient import TestClient
import numpy as np

from app.ocr.expiry_parser import ExpiryOcrResult, parse_expiry_from_text
from app.services.openfoodfacts_service import normalize_openfoodfacts_product


def _make_png_bytes(width: int = 120, height: int = 60) -> bytes:
    """Create a valid in-memory PNG image for upload tests."""
    img = np.full((height, width, 3), 255, dtype=np.uint8)
    ok, encoded = cv2.imencode(".png", img)
    assert ok
    return encoded.tobytes()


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


def test_parse_expiry_statuses_and_formats() -> None:
    today = date(2026, 12, 3)

    # Valid (> 30 days)
    res_valid = parse_expiry_from_text("BEST BEFORE 15/01/2027", today=today)
    assert res_valid.extracted_date == date(2027, 1, 15)
    assert res_valid.date_precision == "exact"
    assert res_valid.status == "valid"
    assert res_valid.days_until_expiry == 43
    assert res_valid.confidence == "high"

    # Expiring soon (within 30 days, including today)
    soon_date = today + timedelta(days=10)
    res_soon = parse_expiry_from_text(
        f"EXP {soon_date.strftime('%Y-%m-%d')}", today=today
    )
    assert res_soon.status == "expiring_soon"
    assert res_soon.days_until_expiry == 10

    res_today = parse_expiry_from_text(
        f"USE BY {today.strftime('%Y-%m-%d')}", today=today
    )
    assert res_today.status == "expiring_soon"
    assert res_today.days_until_expiry == 0

    # Expired
    res_expired = parse_expiry_from_text("EXP 20/11/2026", today=today)
    assert res_expired.status == "expired"
    assert res_expired.days_until_expiry < 0

    # Month/Year precision
    res_month = parse_expiry_from_text("BB 02/2027", today=today)
    assert res_month.extracted_date == date(2027, 2, 28)
    assert res_month.date_precision == "month"
    assert res_month.days_until_expiry is None
    assert any("month and year" in w.lower() for w in res_month.warnings)


def test_parse_expiry_rejects_ambiguous_invalid_and_mfg_dates() -> None:
    today = date(2026, 12, 3)

    # Ambiguous DD/MM vs MM/DD
    res_ambig = parse_expiry_from_text("EXP 05/06/2027", today=today)
    assert res_ambig.extracted_date is None
    assert res_ambig.status == "unreadable"
    assert any("ambiguous" in w.lower() for w in res_ambig.warnings)

    # Invalid calendar date
    res_invalid = parse_expiry_from_text("EXP 31/02/2027", today=today)
    assert res_invalid.extracted_date is None
    assert res_invalid.status == "unreadable"

    # Manufacturing date only -> must not be treated as expiry
    res_mfg_only = parse_expiry_from_text("MFG 20/01/2026", today=today)
    assert res_mfg_only.extracted_date is None
    assert res_mfg_only.status == "unreadable"

    # Manufacturing date followed by expiry date -> picks expiry date
    res_mfg_and_exp = parse_expiry_from_text(
        "MFG 20/01/2026\nEXP 25/05/2027", today=today
    )
    assert res_mfg_and_exp.extracted_date == date(2027, 5, 25)


def test_ocr_endpoint_upload_validation(client: TestClient) -> None:
    # Unauthenticated
    assert (
        client.post(
            "/api/ocr/expiry",
            files={"file": ("label.png", _make_png_bytes(), "image/png")},
        ).status_code
        == 401
    )

    headers = _auth_headers(client)

    # Unsupported file format
    res_mime = client.post(
        "/api/ocr/expiry",
        headers=headers,
        files={"file": ("notes.txt", b"EXP 20/05/2027", "text/plain")},
    )
    assert res_mime.status_code == 415

    # Empty upload
    res_empty = client.post(
        "/api/ocr/expiry",
        headers=headers,
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert res_empty.status_code == 400

    # Corrupted image bytes with valid MIME
    res_corrupt = client.post(
        "/api/ocr/expiry",
        headers=headers,
        files={"file": ("bad.png", b"not-a-real-png-stream", "image/png")},
    )
    assert res_corrupt.status_code == 400

    # Oversized (> 5 MB)
    oversized = b"\x00" * (5 * 1024 * 1024 + 10)
    res_large = client.post(
        "/api/ocr/expiry",
        headers=headers,
        files={"file": ("huge.png", oversized, "image/png")},
    )
    assert res_large.status_code == 413


def test_ocr_endpoint_with_and_without_scan_id_and_ownership(
    client: TestClient, monkeypatch
) -> None:
    headers_a = _auth_headers(client, email="usera@example.com")
    headers_b = _auth_headers(client, email="userb@example.com")

    # Mock Open Food Facts to create a scan record for User A
    sample_product = normalize_openfoodfacts_product(
        "8901234567890",
        {"product_name": "Sample Milk", "nutriments": {}},
    )

    async def mock_fetch(_: str):
        return sample_product

    monkeypatch.setattr("app.routes.scan.fetch_product_by_barcode", mock_fetch)
    scan_res = client.post(
        "/api/scan/barcode",
        headers=headers_a,
        json={"barcode": "8901234567890"},
    )
    scan_id = scan_res.json()["scan_id"]

    # Mock OCR extraction to avoid dependency on OS Tesseract binary
    def mock_extract_valid(_variants):
        return ExpiryOcrResult(
            extracted_date=date(2027, 4, 20),
            date_precision="exact",
            status="valid",
            days_until_expiry=138,
            raw_text="BEST BEFORE 20/04/2027",
            confidence="high",
            warnings=[],
        )

    monkeypatch.setattr("app.routes.ocr.extract_expiry_date", mock_extract_valid)

    # 1. OCR without scan_id works and does not create a scan record
    no_scan_res = client.post(
        "/api/ocr/expiry",
        headers=headers_a,
        files={"file": ("label.png", _make_png_bytes(), "image/png")},
    )
    assert no_scan_res.status_code == 200
    assert no_scan_res.json()["extracted_date"] == "2027-04-20"
    assert no_scan_res.json()["scan_id"] is None
    assert client.get("/api/history", headers=headers_a).json()["total"] == 1

    # 2. User B cannot attach OCR to User A's scan_id
    other_user_res = client.post(
        "/api/ocr/expiry",
        headers=headers_b,
        data={"scan_id": str(scan_id)},
        files={"file": ("label.png", _make_png_bytes(), "image/png")},
    )
    assert other_user_res.status_code == 404

    # 3. User A attaches OCR to their own scan_id and persists extracted_expiry_date
    attach_res = client.post(
        "/api/ocr/expiry",
        headers=headers_a,
        data={"scan_id": str(scan_id)},
        files={"file": ("label.png", _make_png_bytes(), "image/png")},
    )
    assert attach_res.status_code == 200
    assert attach_res.json()["scan_id"] == scan_id

    detail_res = client.get(f"/api/history/{scan_id}", headers=headers_a)
    assert detail_res.status_code == 200
    assert detail_res.json()["extracted_expiry_date"] == "2027-04-20"

    # 4. Unreadable OCR response
    def mock_extract_unreadable(_variants):
        return ExpiryOcrResult(
            extracted_date=None,
            date_precision="none",
            status="unreadable",
            days_until_expiry=None,
            raw_text="",
            confidence="low",
            warnings=["OCR did not detect any readable text in the image."],
        )

    monkeypatch.setattr("app.routes.ocr.extract_expiry_date", mock_extract_unreadable)
    unreadable_res = client.post(
        "/api/ocr/expiry",
        headers=headers_a,
        files={"file": ("blurry.png", _make_png_bytes(), "image/png")},
    )
    assert unreadable_res.status_code == 200
    assert unreadable_res.json()["status"] == "unreadable"
    assert unreadable_res.json()["extracted_date"] is None
