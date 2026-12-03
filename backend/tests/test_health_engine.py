"""Unit tests for allergen detection, condition analysis, and health score engine."""

from app.health_analysis.allergen_checker import check_allergens
from app.health_analysis.condition_analyzer import analyze_conditions
from app.health_analysis.score_engine import calculate_health_score
from app.services.openfoodfacts_service import normalize_openfoodfacts_product


def _make_product(**overrides):
    base = {
        "product_name": "Sample Snack",
        "ingredients_text": "Oats, sugar, vegetable oil, salt.",
        "allergens_tags": [],
        "traces_tags": [],
        "nutriments": {
            "energy-kcal_100g": 380,
            "sugars_100g": 24,
            "carbohydrates_100g": 60,
            "fiber_100g": 4,
            "saturated-fat_100g": 6,
            "trans-fat_100g": 0.0,
            "proteins_100g": 8,
            "sodium_100g": 0.7,
            "sodium_unit": "g",
            "iron_100g": 0.0025,
            "iron_unit": "g",
            "potassium_100g": 0.3,
            "potassium_unit": "g",
        },
    }
    base.update(overrides)
    return normalize_openfoodfacts_product("12345678", base)


def test_allergen_confirmed_possible_and_insufficient() -> None:
    # Confirmed match via allergens_tags
    p_confirmed = _make_product(allergens_tags=["en:peanuts"])
    res_confirmed = check_allergens(
        p_confirmed, [{"allergen_name": "peanuts", "display_name": "Peanuts", "severity": "severe"}]
    )
    assert res_confirmed["status"] == "confirmed_match"
    assert len(res_confirmed["confirmed_matches"]) == 1

    # Possible match via traces_tags & derivative
    p_possible = _make_product(
        ingredients_text="Sugar, cocoa, whey powder.",
        traces_tags=["en:tree-nuts"],
    )
    res_possible = check_allergens(
        p_possible,
        [
            {"allergen_name": "milk", "display_name": "Milk", "severity": "moderate"},
        ],
    )
    assert res_possible["status"] == "possible_match"
    assert len(res_possible["possible_matches"]) == 1

    # Insufficient data when both ingredients and allergens are absent
    p_missing = _make_product(ingredients_text=None, ingredients_tags=[], allergens=None, allergens_tags=[])
    res_missing = check_allergens(
        p_missing, [{"allergen_name": "peanuts", "display_name": "Peanuts", "severity": "severe"}]
    )
    assert res_missing["status"] == "insufficient_data"
    assert res_missing["has_sufficient_data"] is False


def test_condition_analysis_all_five_conditions_and_missing() -> None:
    product = _make_product()
    result = analyze_conditions(
        product,
        [
            "diabetes",
            "high_blood_pressure",
            "high_cholesterol",
            "iron_deficiency",
            "kidney_disease",
        ],
    )
    insights = result["insights"]
    by_cond = {}
    for item in insights:
        by_cond.setdefault(item["condition"], []).append(item)

    # Diabetes: high sugar -> potential_risk
    assert any(i["nutrient"] == "sugars_g" and i["category"] == "potential_risk" for i in by_cond["diabetes"])
    # High blood pressure: 700mg sodium -> potential_risk
    assert any(i["nutrient"] == "sodium_mg" and i["category"] == "potential_risk" for i in by_cond["high_blood_pressure"])
    # High cholesterol: 6g sat fat -> potential_risk
    assert any(i["nutrient"] == "saturated_fat_g" and i["category"] == "potential_risk" for i in by_cond["high_cholesterol"])
    # Iron deficiency: informational only, no treatment claim
    iron_item = by_cond["iron_deficiency"][0]
    assert "cannot determine whether a product treats" in iron_item["explanation"].lower()
    # Kidney disease: caution mode, phosphorus missing -> insufficient_data, others -> needs_attention
    kidney_nutrients = {i["nutrient"]: i for i in by_cond["kidney_disease"]}
    assert kidney_nutrients["phosphorus_mg"]["category"] == "insufficient_data"
    assert kidney_nutrients["potassium_mg"]["category"] == "needs_attention"


def test_score_engine_calculation_and_null_on_missing_data() -> None:
    complete = _make_product()
    score_res = calculate_health_score(complete)
    assert isinstance(score_res["score"], int)
    assert 0 <= score_res["score"] <= 100
    assert score_res["is_medical_assessment"] is False
    assert len(score_res["score_factors"]) >= 4

    incomplete = _make_product(nutriments={"energy-kcal_100g": 100})
    null_res = calculate_health_score(incomplete)
    assert null_res["score"] is None
    assert null_res["category"] == "insufficient_data"
    assert null_res["is_medical_assessment"] is False
