"""Transparent, explainable educational nutrition score engine."""

from typing import Any

from app.health_analysis.rules import EDUCATIONAL_DISCLAIMER, NUTRITION_THRESHOLDS
from app.services.openfoodfacts_service import NormalizedProduct

ESSENTIAL_SCORE_NUTRIENTS = ("energy_kcal", "sugars_g", "saturated_fat_g", "sodium_mg")
BASELINE_SCORE = 75


def calculate_health_score(product: NormalizedProduct) -> dict[str, Any]:
    """Calculate an explainable 0-100 educational nutrition score, or null if data is missing."""
    missing_essential = [
        key for key in ESSENTIAL_SCORE_NUTRIENTS if product.nutriments[key].value is None
    ]
    if missing_essential:
        return {
            "score": None,
            "category": "insufficient_data",
            "score_factors": [],
            "unavailable_reason": (
                "Essential nutritional values are missing: "
                + ", ".join(missing_essential)
                + ". Score cannot be estimated without guessing."
            ),
            "is_medical_assessment": False,
            "disclaimer": EDUCATIONAL_DISCLAIMER,
        }

    score = BASELINE_SCORE
    factors: list[dict[str, Any]] = [
        {
            "factor": "baseline",
            "impact": BASELINE_SCORE,
            "reason": "Starting reference baseline before nutrient adjustments.",
        }
    ]

    sugars = product.nutriments["sugars_g"].value
    sugar_ref = NUTRITION_THRESHOLDS["sugars_g"]
    if sugars >= sugar_ref["high_min"]:
        score -= 20
        factors.append(
            {
                "factor": "sugars_g",
                "impact": -20,
                "reason": f"High sugar ({sugars} g/100g >= {sugar_ref['high_min']} g/100g).",
            }
        )
    elif sugars > sugar_ref["low_max"]:
        score -= 10
        factors.append(
            {
                "factor": "sugars_g",
                "impact": -10,
                "reason": f"Moderate sugar ({sugars} g/100g > {sugar_ref['low_max']} g/100g).",
            }
        )
    else:
        score += 5
        factors.append(
            {
                "factor": "sugars_g",
                "impact": 5,
                "reason": f"Low sugar ({sugars} g/100g <= {sugar_ref['low_max']} g/100g).",
            }
        )

    sat_fat = product.nutriments["saturated_fat_g"].value
    sat_ref = NUTRITION_THRESHOLDS["saturated_fat_g"]
    if sat_fat >= sat_ref["high_min"]:
        score -= 18
        factors.append(
            {
                "factor": "saturated_fat_g",
                "impact": -18,
                "reason": f"High saturated fat ({sat_fat} g/100g >= {sat_ref['high_min']} g/100g).",
            }
        )
    elif sat_fat > sat_ref["low_max"]:
        score -= 8
        factors.append(
            {
                "factor": "saturated_fat_g",
                "impact": -8,
                "reason": f"Moderate saturated fat ({sat_fat} g/100g > {sat_ref['low_max']} g/100g).",
            }
        )
    else:
        score += 5
        factors.append(
            {
                "factor": "saturated_fat_g",
                "impact": 5,
                "reason": f"Low saturated fat ({sat_fat} g/100g <= {sat_ref['low_max']} g/100g).",
            }
        )

    sodium = product.nutriments["sodium_mg"].value
    sodium_ref = NUTRITION_THRESHOLDS["sodium_mg"]
    if sodium >= sodium_ref["high_min"]:
        score -= 20
        factors.append(
            {
                "factor": "sodium_mg",
                "impact": -20,
                "reason": f"High sodium ({sodium} mg/100g >= {sodium_ref['high_min']} mg/100g).",
            }
        )
    elif sodium > sodium_ref["low_max"]:
        score -= 10
        factors.append(
            {
                "factor": "sodium_mg",
                "impact": -10,
                "reason": f"Moderate sodium ({sodium} mg/100g > {sodium_ref['low_max']} mg/100g).",
            }
        )
    else:
        score += 5
        factors.append(
            {
                "factor": "sodium_mg",
                "impact": 5,
                "reason": f"Low sodium ({sodium} mg/100g <= {sodium_ref['low_max']} mg/100g).",
            }
        )

    trans_fat = product.nutriments["trans_fat_g"].value
    trans_ref = NUTRITION_THRESHOLDS["trans_fat_g"]
    if trans_fat is not None and trans_fat >= trans_ref["high_min"]:
        score -= 15
        factors.append(
            {
                "factor": "trans_fat_g",
                "impact": -15,
                "reason": f"Contains trans fat ({trans_fat} g/100g >= {trans_ref['high_min']} g/100g).",
            }
        )

    fiber = product.nutriments["fiber_g"].value
    fiber_ref = NUTRITION_THRESHOLDS["fiber_g"]
    if fiber is not None:
        if fiber >= fiber_ref["high_min"]:
            score += 10
            factors.append(
                {
                    "factor": "fiber_g",
                    "impact": 10,
                    "reason": f"High dietary fibre ({fiber} g/100g >= {fiber_ref['high_min']} g/100g).",
                }
            )
        elif fiber >= fiber_ref["source_min"]:
            score += 5
            factors.append(
                {
                    "factor": "fiber_g",
                    "impact": 5,
                    "reason": f"Source of dietary fibre ({fiber} g/100g >= {fiber_ref['source_min']} g/100g).",
                }
            )

    protein = product.nutriments["proteins_g"].value
    protein_ref = NUTRITION_THRESHOLDS["proteins_g"]
    if protein is not None and protein >= protein_ref["notable_min"]:
        score += 5
        factors.append(
            {
                "factor": "proteins_g",
                "impact": 5,
                "reason": f"Notable protein content ({protein} g/100g >= {protein_ref['notable_min']} g/100g).",
            }
        )

    clamped = max(0, min(100, score))
    if clamped >= 75:
        category = "potential_benefit"
    elif clamped >= 45:
        category = "needs_attention"
    else:
        category = "potential_risk"

    return {
        "score": clamped,
        "category": category,
        "score_factors": factors,
        "unavailable_reason": None,
        "is_medical_assessment": False,
        "disclaimer": EDUCATIONAL_DISCLAIMER,
    }


def derive_overall_category(
    allergen_analysis: dict[str, Any],
    condition_analysis: dict[str, Any],
    health_score: dict[str, Any],
) -> str:
    """Combine allergen, condition, and score results without hiding risks or missing data."""
    if allergen_analysis["confirmed_matches"]:
        return "potential_risk"

    insight_categories = [
        item["category"] for item in condition_analysis.get("insights", [])
    ]
    if "potential_risk" in insight_categories:
        return "potential_risk"

    if allergen_analysis["possible_matches"]:
        return "needs_attention"

    if health_score["score"] is None or allergen_analysis["status"] == "insufficient_data":
        return "insufficient_data"

    if "needs_attention" in insight_categories or health_score["category"] == "needs_attention":
        return "needs_attention"

    if health_score["category"] == "potential_risk":
        return "potential_risk"

    if "insufficient_data" in insight_categories and not any(
        c in insight_categories for c in ("potential_benefit", "needs_attention")
    ):
        return "insufficient_data"

    return "potential_benefit"
