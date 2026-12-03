"""Unit tests for Open Food Facts client and nutrition unit normalization."""

import asyncio
import httpx
import pytest

from app.services.openfoodfacts_service import (
    CUSTOM_USER_AGENT,
    ExternalServiceError,
    ExternalServiceTimeoutError,
    ProductNotFoundError,
    fetch_product_by_barcode,
)


def test_openfoodfacts_success_and_unit_normalization() -> None:
    captured_headers: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.update(dict(request.headers))
        return httpx.Response(
            200,
            json={
                "status": 1,
                "product": {
                    "product_name": "Whole Grain Oats",
                    "brands": "Nature Bowl",
                    "quantity": "500 g",
                    "ingredients_text": "Whole grain rolled oats.",
                    "allergens_tags": ["en:gluten"],
                    "nutriments": {
                        "energy_100g": 1548,
                        "energy_unit": "kJ",
                        "sugars_100g": 1200,
                        "sugars_unit": "mg",
                        "carbohydrates_100g": 60,
                        "carbohydrates_unit": "g",
                        "fiber_100g": 10,
                        "fiber_unit": "g",
                        "saturated-fat_100g": 1.2,
                        "saturated-fat_unit": "g",
                        "proteins_100g": 13,
                        "proteins_unit": "g",
                        "salt_100g": 0.5,
                        "salt_unit": "g",
                    },
                },
            },
        )

    transport = httpx.MockTransport(handler)
    product = asyncio.run(fetch_product_by_barcode("8901234567890", transport=transport))

    assert captured_headers.get("user-agent") == CUSTOM_USER_AGENT
    assert product.product_name == "Whole Grain Oats"
    assert product.nutriments["energy_kcal"].value == pytest.approx(369.98, rel=1e-2)
    assert product.nutriments["sugars_g"].value == pytest.approx(1.2)
    assert product.nutriments["sugars_g"].original_unit == "mg"
    # Salt (0.5g) converted to sodium (0.5 * 400 = 200 mg) when sodium is absent
    assert product.nutriments["sodium_mg"].value == pytest.approx(200.0)
    assert "Salt" not in product.missing_fields


def test_openfoodfacts_missing_nutrition_not_assumed_zero() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "status": 1,
                "product": {
                    "product_name": "Minimal Record",
                    "nutriments": {},
                },
            },
        )

    product = asyncio.run(
        fetch_product_by_barcode("12345678", transport=httpx.MockTransport(handler))
    )
    assert product.nutriments["sugars_g"].value is None
    assert product.nutriments["sodium_mg"].value is None
    assert "sugars_g" in product.missing_fields
    assert "ingredients" in product.missing_fields


def test_openfoodfacts_not_found() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": 0, "status_verbose": "product not found"})

    with pytest.raises(ProductNotFoundError):
        asyncio.run(
            fetch_product_by_barcode("00000000", transport=httpx.MockTransport(handler))
        )


def test_openfoodfacts_timeout() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("Timed out", request=request)

    with pytest.raises(ExternalServiceTimeoutError):
        asyncio.run(
            fetch_product_by_barcode("12345678", transport=httpx.MockTransport(handler))
        )


def test_openfoodfacts_network_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection failed", request=request)

    with pytest.raises(ExternalServiceError):
        asyncio.run(
            fetch_product_by_barcode("12345678", transport=httpx.MockTransport(handler))
        )
