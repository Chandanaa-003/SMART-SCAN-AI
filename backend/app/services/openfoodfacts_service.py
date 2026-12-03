"""Open Food Facts API v2 client and product/nutrition normalizer."""

import re
from dataclasses import dataclass, field
from typing import Any

import httpx

OPENFOODFACTS_BASE_URL = "https://world.openfoodfacts.org/api/v2/product"
CUSTOM_USER_AGENT = "SmartScanAI/1.0 (Educational Health Analysis App)"
DEFAULT_TIMEOUT = httpx.Timeout(8.0, connect=5.0)


class InvalidBarcodeError(ValueError):
    """Raised when a barcode string does not match valid format rules."""


class ProductNotFoundError(Exception):
    """Raised when Open Food Facts has no record for the requested barcode."""


class ExternalServiceTimeoutError(Exception):
    """Raised when Open Food Facts times out."""


class ExternalServiceError(Exception):
    """Raised when Open Food Facts fails due to network or HTTP errors."""


@dataclass
class NormalizedNutrient:
    """Represents a single nutrient with both original and normalized units."""

    key: str
    label: str
    value: float | None
    unit: str
    original_value: float | None = None
    original_unit: str | None = None
    derived_note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": self.label,
            "value": self.value,
            "unit": self.unit,
            "original_value": self.original_value,
            "original_unit": self.original_unit,
            "derived_note": self.derived_note,
        }


@dataclass
class NormalizedProduct:
    """Normalized product snapshot extracted from Open Food Facts."""

    barcode: str
    product_name: str | None
    brands: str | None
    image_url: str | None
    quantity: str | None
    ingredients_text: str | None
    ingredients_tags: list[str]
    allergens: str | None
    allergens_tags: list[str]
    traces: str | None
    traces_tags: list[str]
    nutriments: dict[str, NormalizedNutrient]
    missing_fields: list[str] = field(default_factory=list)

    def to_product_dict(self) -> dict[str, Any]:
        return {
            "barcode": self.barcode,
            "product_name": self.product_name,
            "brands": self.brands,
            "image_url": self.image_url,
            "quantity": self.quantity,
            "ingredients_text": self.ingredients_text,
            "ingredients_tags": self.ingredients_tags,
            "allergens": self.allergens,
            "allergens_tags": self.allergens_tags,
            "traces": self.traces,
            "traces_tags": self.traces_tags,
        }

    def to_nutrition_dict(self) -> dict[str, dict[str, Any]]:
        return {k: v.to_dict() for k, v in self.nutriments.items()}


def validate_barcode(barcode: str) -> str:
    """Validate and normalize a barcode string (8-14 digits)."""
    cleaned = barcode.strip()
    if not re.fullmatch(r"\d{8,14}", cleaned):
        raise InvalidBarcodeError(
            "Barcode must be an 8 to 14 digit numeric code."
        )
    return cleaned


def _to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    return num if num >= 0 else None


def _convert_mass_unit(value: float, from_unit: str, target_unit: str) -> float:
    """Convert mass units (g, mg, ug/µg) to target_unit ('g' or 'mg')."""
    unit = (from_unit or "g").strip().lower()
    if unit in ("ug", "µg", "mcg"):
        grams = value / 1_000_000.0
    elif unit == "mg":
        grams = value / 1_000.0
    elif unit == "kg":
        grams = value * 1_000.0
    else:
        grams = value

    if target_unit == "mg":
        return round(grams * 1_000.0, 3)
    return round(grams, 4)


def _extract_mass_nutrient(
    raw_nutriments: dict[str, Any],
    off_key: str,
    out_key: str,
    label: str,
    target_unit: str,
) -> NormalizedNutrient:
    raw_val = _to_float(raw_nutriments.get(f"{off_key}_100g"))
    if raw_val is None:
        return NormalizedNutrient(
            key=out_key, label=label, value=None, unit=target_unit
        )

    orig_unit = str(raw_nutriments.get(f"{off_key}_unit") or "g").strip()
    norm_val = _convert_mass_unit(raw_val, orig_unit, target_unit)
    return NormalizedNutrient(
        key=out_key,
        label=label,
        value=norm_val,
        unit=target_unit,
        original_value=raw_val,
        original_unit=orig_unit,
    )


def _extract_energy_kcal(raw_nutriments: dict[str, Any]) -> NormalizedNutrient:
    kcal = _to_float(raw_nutriments.get("energy-kcal_100g"))
    if kcal is not None:
        orig_unit = str(raw_nutriments.get("energy-kcal_unit") or "kcal").strip()
        if orig_unit.lower() == "kj":
            norm_kcal = round(kcal / 4.184, 2)
        else:
            norm_kcal = round(kcal, 2)
        return NormalizedNutrient(
            key="energy_kcal",
            label="Energy",
            value=norm_kcal,
            unit="kcal",
            original_value=kcal,
            original_unit=orig_unit,
        )

    kj = _to_float(raw_nutriments.get("energy_100g"))
    if kj is not None:
        orig_unit = str(raw_nutriments.get("energy_unit") or "kJ").strip()
        norm_kcal = round(kj / 4.184, 2) if orig_unit.lower() == "kj" else round(kj, 2)
        return NormalizedNutrient(
            key="energy_kcal",
            label="Energy",
            value=norm_kcal,
            unit="kcal",
            original_value=kj,
            original_unit=orig_unit,
            derived_note="Converted from kJ to kcal" if orig_unit.lower() == "kj" else None,
        )

    return NormalizedNutrient(key="energy_kcal", label="Energy", value=None, unit="kcal")


def normalize_openfoodfacts_product(
    barcode: str, raw_product: dict[str, Any]
) -> NormalizedProduct:
    """Normalize raw Open Food Facts product JSON without inventing missing values."""
    raw_nutriments = raw_product.get("nutriments") or {}
    if not isinstance(raw_nutriments, dict):
        raw_nutriments = {}

    nutriments: dict[str, NormalizedNutrient] = {
        "energy_kcal": _extract_energy_kcal(raw_nutriments),
        "fat_g": _extract_mass_nutrient(raw_nutriments, "fat", "fat_g", "Total Fat", "g"),
        "saturated_fat_g": _extract_mass_nutrient(
            raw_nutriments, "saturated-fat", "saturated_fat_g", "Saturated Fat", "g"
        ),
        "trans_fat_g": _extract_mass_nutrient(
            raw_nutriments, "trans-fat", "trans_fat_g", "Trans Fat", "g"
        ),
        "carbohydrates_g": _extract_mass_nutrient(
            raw_nutriments, "carbohydrates", "carbohydrates_g", "Carbohydrates", "g"
        ),
        "sugars_g": _extract_mass_nutrient(
            raw_nutriments, "sugars", "sugars_g", "Sugars", "g"
        ),
        "fiber_g": _extract_mass_nutrient(
            raw_nutriments, "fiber", "fiber_g", "Dietary Fibre", "g"
        ),
        "proteins_g": _extract_mass_nutrient(
            raw_nutriments, "proteins", "proteins_g", "Protein", "g"
        ),
        "salt_g": _extract_mass_nutrient(raw_nutriments, "salt", "salt_g", "Salt", "g"),
        "sodium_mg": _extract_mass_nutrient(
            raw_nutriments, "sodium", "sodium_mg", "Sodium", "mg"
        ),
        "iron_mg": _extract_mass_nutrient(
            raw_nutriments, "iron", "iron_mg", "Iron", "mg"
        ),
        "potassium_mg": _extract_mass_nutrient(
            raw_nutriments, "potassium", "potassium_mg", "Potassium", "mg"
        ),
        "phosphorus_mg": _extract_mass_nutrient(
            raw_nutriments, "phosphorus", "phosphorus_mg", "Phosphorus", "mg"
        ),
    }

    # Derive sodium (mg) from explicit salt (g) only when sodium is unavailable.
    if nutriments["sodium_mg"].value is None and nutriments["salt_g"].value is not None:
        salt_g = nutriments["salt_g"].value
        nutriments["sodium_mg"] = NormalizedNutrient(
            key="sodium_mg",
            label="Sodium",
            value=round(salt_g * 400.0, 2),
            unit="mg",
            original_value=nutriments["salt_g"].original_value,
            original_unit=nutriments["salt_g"].original_unit,
            derived_note="Estimated from salt (sodium mg = salt g * 400)",
        )

    def _clean_str(val: Any) -> str | None:
        if not isinstance(val, str):
            return None
        s = val.strip()
        return s if s else None

    def _clean_tags(val: Any) -> list[str]:
        if not isinstance(val, list):
            return []
        return [str(item).strip() for item in val if str(item).strip()]

    product_name = _clean_str(raw_product.get("product_name")) or _clean_str(
        raw_product.get("product_name_en")
    )
    brands = _clean_str(raw_product.get("brands"))
    image_url = _clean_str(raw_product.get("image_front_url")) or _clean_str(
        raw_product.get("image_url")
    )
    quantity = _clean_str(raw_product.get("quantity"))
    ingredients_text = _clean_str(raw_product.get("ingredients_text")) or _clean_str(
        raw_product.get("ingredients_text_en")
    )
    ingredients_tags = _clean_tags(raw_product.get("ingredients_tags"))
    allergens = _clean_str(raw_product.get("allergens"))
    allergens_tags = _clean_tags(raw_product.get("allergens_tags"))
    traces = _clean_str(raw_product.get("traces"))
    traces_tags = _clean_tags(raw_product.get("traces_tags"))

    missing_fields: list[str] = []
    if not product_name:
        missing_fields.append("product_name")
    if not ingredients_text and not ingredients_tags:
        missing_fields.append("ingredients")
    if not allergens and not allergens_tags and not ingredients_text:
        missing_fields.append("allergens")

    for req_key in ("energy_kcal", "sugars_g", "saturated_fat_g", "sodium_mg", "proteins_g"):
        if nutriments[req_key].value is None:
            missing_fields.append(req_key)

    return NormalizedProduct(
        barcode=barcode,
        product_name=product_name,
        brands=brands,
        image_url=image_url,
        quantity=quantity,
        ingredients_text=ingredients_text,
        ingredients_tags=ingredients_tags,
        allergens=allergens,
        allergens_tags=allergens_tags,
        traces=traces,
        traces_tags=traces_tags,
        nutriments=nutriments,
        missing_fields=missing_fields,
    )


async def fetch_product_by_barcode(
    barcode: str,
    transport: httpx.AsyncBaseTransport | None = None,
) -> NormalizedProduct:
    """Fetch and normalize product details from Open Food Facts API v2."""
    cleaned_barcode = validate_barcode(barcode)
    url = f"{OPENFOODFACTS_BASE_URL}/{cleaned_barcode}.json"
    headers = {"User-Agent": CUSTOM_USER_AGENT, "Accept": "application/json"}

    try:
        async with httpx.AsyncClient(
            timeout=DEFAULT_TIMEOUT, transport=transport
        ) as client:
            response = await client.get(url, headers=headers)
    except httpx.TimeoutException as exc:
        raise ExternalServiceTimeoutError(
            "Open Food Facts request timed out. Please try again."
        ) from exc
    except httpx.RequestError as exc:
        raise ExternalServiceError(
            "Unable to reach Open Food Facts right now."
        ) from exc

    if response.status_code == 404:
        raise ProductNotFoundError(
            f"Product with barcode '{cleaned_barcode}' was not found in Open Food Facts."
        )
    if response.status_code >= 500:
        raise ExternalServiceError(
            f"Open Food Facts returned upstream error ({response.status_code})."
        )
    if response.status_code != 200:
        raise ExternalServiceError(
            f"Unexpected response from Open Food Facts ({response.status_code})."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise ExternalServiceError(
            "Invalid JSON received from Open Food Facts."
        ) from exc

    if not isinstance(payload, dict) or payload.get("status") == 0 or not payload.get("product"):
        raise ProductNotFoundError(
            f"Product with barcode '{cleaned_barcode}' was not found in Open Food Facts."
        )

    return normalize_openfoodfacts_product(cleaned_barcode, payload["product"])
