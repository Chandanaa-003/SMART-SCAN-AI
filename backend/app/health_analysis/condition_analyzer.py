"""Condition-based nutritional analysis using transparent reference thresholds."""

from typing import Any

from app.health_analysis.rules import EDUCATIONAL_DISCLAIMER, NUTRITION_THRESHOLDS
from app.services.openfoodfacts_service import NormalizedProduct


def _insight(
    condition: str,
    nutrient: str,
    category: str,
    value_display: str | None,
    explanation: str,
    reference: str,
) -> dict[str, Any]:
    return {
        "condition": condition,
        "nutrient": nutrient,
        "category": category,
        "value": value_display,
        "explanation": explanation,
        "reference": reference,
    }


def _analyze_diabetes(product: NormalizedProduct) -> list[dict[str, Any]]:
    insights: list[dict[str, Any]] = []
    sugars = product.nutriments["sugars_g"].value
    carbs = product.nutriments["carbohydrates_g"].value
    fiber = product.nutriments["fiber_g"].value

    sugar_ref = NUTRITION_THRESHOLDS["sugars_g"]
    if sugars is None:
        insights.append(
            _insight(
                "diabetes",
                "sugars_g",
                "insufficient_data",
                None,
                "Sugar content is missing; cannot assess sugar impact.",
                sugar_ref["source"],
            )
        )
    elif sugars >= sugar_ref["high_min"]:
        insights.append(
            _insight(
                "diabetes",
                "sugars_g",
                "potential_risk",
                f"{sugars} g/100g",
                f"High sugar content ({sugars} g/100g >= {sugar_ref['high_min']} g/100g).",
                sugar_ref["source"],
            )
        )
    elif sugars > sugar_ref["low_max"]:
        insights.append(
            _insight(
                "diabetes",
                "sugars_g",
                "needs_attention",
                f"{sugars} g/100g",
                f"Moderate sugar content ({sugars} g/100g); monitor portion size.",
                sugar_ref["source"],
            )
        )
    else:
        insights.append(
            _insight(
                "diabetes",
                "sugars_g",
                "potential_benefit",
                f"{sugars} g/100g",
                f"Low sugar content ({sugars} g/100g <= {sugar_ref['low_max']} g/100g).",
                sugar_ref["source"],
            )
        )

    carb_ref = NUTRITION_THRESHOLDS["carbohydrates_g"]
    if carbs is None:
        insights.append(
            _insight(
                "diabetes",
                "carbohydrates_g",
                "insufficient_data",
                None,
                "Total carbohydrate content is missing.",
                carb_ref["source"],
            )
        )
    elif carbs >= carb_ref["high_min"]:
        insights.append(
            _insight(
                "diabetes",
                "carbohydrates_g",
                "needs_attention",
                f"{carbs} g/100g",
                f"High carbohydrate density ({carbs} g/100g); consider serving size.",
                carb_ref["source"],
            )
        )
    else:
        insights.append(
            _insight(
                "diabetes",
                "carbohydrates_g",
                "potential_benefit",
                f"{carbs} g/100g",
                f"Carbohydrate content is {carbs} g/100g.",
                carb_ref["source"],
            )
        )

    fiber_ref = NUTRITION_THRESHOLDS["fiber_g"]
    if fiber is None:
        insights.append(
            _insight(
                "diabetes",
                "fiber_g",
                "insufficient_data",
                None,
                "Dietary fibre content is not reported.",
                fiber_ref["source"],
            )
        )
    elif fiber >= fiber_ref["source_min"]:
        insights.append(
            _insight(
                "diabetes",
                "fiber_g",
                "potential_benefit",
                f"{fiber} g/100g",
                f"Contains dietary fibre ({fiber} g/100g >= {fiber_ref['source_min']} g/100g).",
                fiber_ref["source"],
            )
        )
    else:
        insights.append(
            _insight(
                "diabetes",
                "fiber_g",
                "needs_attention",
                f"{fiber} g/100g",
                f"Low dietary fibre ({fiber} g/100g < {fiber_ref['source_min']} g/100g).",
                fiber_ref["source"],
            )
        )
    return insights


def _analyze_high_blood_pressure(product: NormalizedProduct) -> list[dict[str, Any]]:
    sodium = product.nutriments["sodium_mg"].value
    salt = product.nutriments["salt_g"].value
    ref = NUTRITION_THRESHOLDS["sodium_mg"]

    if sodium is None:
        return [
            _insight(
                "high_blood_pressure",
                "sodium_mg",
                "insufficient_data",
                None,
                "Sodium and salt values are missing; cannot evaluate sodium impact.",
                ref["source"],
            )
        ]

    salt_note = f" (salt: {salt} g/100g)" if salt is not None else ""
    if sodium >= ref["high_min"]:
        return [
            _insight(
                "high_blood_pressure",
                "sodium_mg",
                "potential_risk",
                f"{sodium} mg/100g",
                f"High sodium ({sodium} mg/100g >= {ref['high_min']} mg/100g){salt_note}.",
                ref["source"],
            )
        ]
    if sodium > ref["low_max"]:
        return [
            _insight(
                "high_blood_pressure",
                "sodium_mg",
                "needs_attention",
                f"{sodium} mg/100g",
                f"Moderate sodium ({sodium} mg/100g){salt_note}; monitor total daily intake.",
                ref["source"],
            )
        ]
    return [
        _insight(
            "high_blood_pressure",
            "sodium_mg",
            "potential_benefit",
            f"{sodium} mg/100g",
            f"Low sodium ({sodium} mg/100g <= {ref['low_max']} mg/100g){salt_note}.",
            ref["source"],
        )
    ]


def _analyze_high_cholesterol(product: NormalizedProduct) -> list[dict[str, Any]]:
    insights: list[dict[str, Any]] = []
    sat_fat = product.nutriments["saturated_fat_g"].value
    trans_fat = product.nutriments["trans_fat_g"].value

    sat_ref = NUTRITION_THRESHOLDS["saturated_fat_g"]
    if sat_fat is None:
        insights.append(
            _insight(
                "high_cholesterol",
                "saturated_fat_g",
                "insufficient_data",
                None,
                "Saturated fat content is missing.",
                sat_ref["source"],
            )
        )
    elif sat_fat >= sat_ref["high_min"]:
        insights.append(
            _insight(
                "high_cholesterol",
                "saturated_fat_g",
                "potential_risk",
                f"{sat_fat} g/100g",
                f"High saturated fat ({sat_fat} g/100g >= {sat_ref['high_min']} g/100g).",
                sat_ref["source"],
            )
        )
    elif sat_fat > sat_ref["low_max"]:
        insights.append(
            _insight(
                "high_cholesterol",
                "saturated_fat_g",
                "needs_attention",
                f"{sat_fat} g/100g",
                f"Moderate saturated fat ({sat_fat} g/100g); consume mindfully.",
                sat_ref["source"],
            )
        )
    else:
        insights.append(
            _insight(
                "high_cholesterol",
                "saturated_fat_g",
                "potential_benefit",
                f"{sat_fat} g/100g",
                f"Low saturated fat ({sat_fat} g/100g <= {sat_ref['low_max']} g/100g).",
                sat_ref["source"],
            )
        )

    trans_ref = NUTRITION_THRESHOLDS["trans_fat_g"]
    if trans_fat is not None:
        if trans_fat >= trans_ref["high_min"]:
            insights.append(
                _insight(
                    "high_cholesterol",
                    "trans_fat_g",
                    "potential_risk",
                    f"{trans_fat} g/100g",
                    f"Contains notable trans fat ({trans_fat} g/100g).",
                    trans_ref["source"],
                )
            )
        else:
            insights.append(
                _insight(
                    "high_cholesterol",
                    "trans_fat_g",
                    "potential_benefit",
                    f"{trans_fat} g/100g",
                    f"Low or minimal reported trans fat ({trans_fat} g/100g).",
                    trans_ref["source"],
                )
            )
    return insights


def _analyze_iron_deficiency(product: NormalizedProduct) -> list[dict[str, Any]]:
    iron = product.nutriments["iron_mg"].value
    note = (
        "Iron content alone cannot determine whether a product treats, cures, or "
        "improves iron deficiency; absorption depends on diet and clinical guidance."
    )
    if iron is None:
        return [
            _insight(
                "iron_deficiency",
                "iron_mg",
                "insufficient_data",
                None,
                f"Iron content is not reported on this product record. {note}",
                "Open Food Facts label data (informational only)",
            )
        ]

    return [
        _insight(
            "iron_deficiency",
            "iron_mg",
            "potential_benefit" if iron >= 2.1 else "needs_attention",
            f"{iron} mg/100g",
            f"Reported iron content is {iron} mg/100g. {note}",
            "Informational nutrition label display only (not medical treatment)",
        )
    ]


def _analyze_kidney_disease(product: NormalizedProduct) -> list[dict[str, Any]]:
    """Caution mode: display relevant nutrients without universal thresholds."""
    caution_note = (
        "Kidney disease caution mode: Safe limits for sodium, potassium, phosphorus, "
        "and protein vary significantly by CKD stage, dialysis status, and individual "
        "lab values. Review these figures with your clinician or renal dietitian."
    )
    tracked = [
        ("sodium_mg", "mg/100g"),
        ("potassium_mg", "mg/100g"),
        ("phosphorus_mg", "mg/100g"),
        ("proteins_g", "g/100g"),
    ]
    insights: list[dict[str, Any]] = []
    for key, unit in tracked:
        val = product.nutriments[key].value
        if val is None:
            insights.append(
                _insight(
                    "kidney_disease",
                    key,
                    "insufficient_data",
                    None,
                    f"{product.nutriments[key].label} is not reported. {caution_note}",
                    "Individualized renal nutrition guidance required",
                )
            )
        else:
            insights.append(
                _insight(
                    "kidney_disease",
                    key,
                    "needs_attention",
                    f"{val} {unit}",
                    f"Reported {product.nutriments[key].label.lower()}: {val} {unit}. {caution_note}",
                    "Individualized renal nutrition guidance required",
                )
            )
    return insights


def _analyze_general_nutrition(product: NormalizedProduct) -> list[dict[str, Any]]:
    """Fallback general nutrition observations when user has no saved conditions."""
    insights: list[dict[str, Any]] = []
    sugars = product.nutriments["sugars_g"].value
    sodium = product.nutriments["sodium_mg"].value
    sat_fat = product.nutriments["saturated_fat_g"].value

    if sugars is not None:
        ref = NUTRITION_THRESHOLDS["sugars_g"]
        cat = "needs_attention" if sugars >= ref["high_min"] else "potential_benefit" if sugars <= ref["low_max"] else "needs_attention"
        insights.append(
            _insight(
                "general_nutrition",
                "sugars_g",
                cat,
                f"{sugars} g/100g",
                f"Sugars: {sugars} g/100g.",
                ref["source"],
            )
        )
    if sodium is not None:
        ref = NUTRITION_THRESHOLDS["sodium_mg"]
        cat = "needs_attention" if sodium >= ref["high_min"] else "potential_benefit" if sodium <= ref["low_max"] else "needs_attention"
        insights.append(
            _insight(
                "general_nutrition",
                "sodium_mg",
                cat,
                f"{sodium} mg/100g",
                f"Sodium: {sodium} mg/100g.",
                ref["source"],
            )
        )
    if sat_fat is not None:
        ref = NUTRITION_THRESHOLDS["saturated_fat_g"]
        cat = "needs_attention" if sat_fat >= ref["high_min"] else "potential_benefit" if sat_fat <= ref["low_max"] else "needs_attention"
        insights.append(
            _insight(
                "general_nutrition",
                "saturated_fat_g",
                cat,
                f"{sat_fat} g/100g",
                f"Saturated fat: {sat_fat} g/100g.",
                ref["source"],
            )
        )
    if not insights:
        insights.append(
            _insight(
                "general_nutrition",
                "nutrition_facts",
                "insufficient_data",
                None,
                "Essential nutrition facts are missing from this product record.",
                "Open Food Facts label data",
            )
        )
    return insights


_CONDITION_HANDLERS = {
    "diabetes": _analyze_diabetes,
    "high_blood_pressure": _analyze_high_blood_pressure,
    "high_cholesterol": _analyze_high_cholesterol,
    "iron_deficiency": _analyze_iron_deficiency,
    "kidney_disease": _analyze_kidney_disease,
}


def analyze_conditions(
    product: NormalizedProduct,
    conditions: list[str],
) -> dict[str, Any]:
    """Run condition-specific (or general) nutritional analysis."""
    insights: list[dict[str, Any]] = []
    if not conditions:
        insights.extend(_analyze_general_nutrition(product))
    else:
        for code in conditions:
            handler = _CONDITION_HANDLERS.get(code)
            if handler is not None:
                insights.extend(handler(product))

    return {
        "evaluated_conditions": conditions,
        "insights": insights,
        "disclaimer": EDUCATIONAL_DISCLAIMER,
    }
