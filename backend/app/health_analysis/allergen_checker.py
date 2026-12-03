"""Conservative allergen detection engine with confirmed/possible/insufficient states."""

import re
from typing import Any

from app.health_analysis.rules import CROSS_CONTAMINATION_NOTE
from app.services.openfoodfacts_service import NormalizedProduct

# Reliable allergen synonym/derivative mappings.
# Direct terms are treated as confirmed when in allergen/ingredient declarations;
# derivative terms are treated as possible matches unless explicitly declared.
ALLERGEN_SYNONYMS: dict[str, dict[str, list[str]]] = {
    "peanut": {
        "direct": ["peanut", "peanuts", "arachis", "groundnut", "groundnuts"],
        "derivatives": ["arachis oil", "peanut oil", "peanut flour"],
    },
    "peanuts": {
        "direct": ["peanut", "peanuts", "arachis", "groundnut", "groundnuts"],
        "derivatives": ["arachis oil", "peanut oil", "peanut flour"],
    },
    "milk": {
        "direct": ["milk", "dairy", "cows milk", "cow milk"],
        "derivatives": ["whey", "casein", "caseinate", "lactose", "milk solids", "butterfat"],
    },
    "egg": {
        "direct": ["egg", "eggs"],
        "derivatives": ["albumin", "albumen", "lysozyme", "ovomucoid"],
    },
    "eggs": {
        "direct": ["egg", "eggs"],
        "derivatives": ["albumin", "albumen", "lysozyme", "ovomucoid"],
    },
    "soy": {
        "direct": ["soy", "soya", "soybean", "soybeans", "soya bean"],
        "derivatives": ["soy lecithin", "soya lecithin", "textured vegetable protein"],
    },
    "wheat": {
        "direct": ["wheat", "whole wheat", "wheat flour"],
        "derivatives": ["semolina", "durum", "spelt", "farina", "kamut"],
    },
    "gluten": {
        "direct": ["gluten", "wheat", "barley", "rye"],
        "derivatives": ["malt", "spelt", "triticale", "oats"],
    },
    "tree nut": {
        "direct": [
            "tree nut",
            "tree nuts",
            "almond",
            "almonds",
            "cashew",
            "cashews",
            "walnut",
            "walnuts",
            "hazelnut",
            "hazelnuts",
            "pecan",
            "pecans",
            "pistachio",
            "pistachios",
            "macadamia",
            "brazil nut",
        ],
        "derivatives": ["praline", "marzipan", "nut paste"],
    },
    "tree nuts": {
        "direct": [
            "tree nut",
            "tree nuts",
            "almond",
            "almonds",
            "cashew",
            "cashews",
            "walnut",
            "walnuts",
            "hazelnut",
            "hazelnuts",
            "pecan",
            "pecans",
            "pistachio",
            "pistachios",
            "macadamia",
            "brazil nut",
        ],
        "derivatives": ["praline", "marzipan", "nut paste"],
    },
    "fish": {
        "direct": ["fish", "cod", "salmon", "tuna", "anchovy", "anchovies", "sardine"],
        "derivatives": ["fish sauce", "fish gelatin"],
    },
    "shellfish": {
        "direct": [
            "shellfish",
            "crustacean",
            "crustaceans",
            "shrimp",
            "prawn",
            "prawns",
            "crab",
            "lobster",
            "mollusc",
            "molluscs",
        ],
        "derivatives": ["chitosan"],
    },
    "sesame": {
        "direct": ["sesame", "sesame seed", "sesame seeds"],
        "derivatives": ["tahini", "sesame oil"],
    },
}


def _normalize_text(text: str) -> str:
    """Lowercase, strip language tag prefixes (e.g., en:), and normalize punctuation."""
    cleaned = re.sub(r"\b[a-z]{2}:", " ", text.lower())
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    return " ".join(cleaned.split())


def _split_may_contain(ingredients_text: str) -> tuple[str, str]:
    """Separate main ingredients text from trailing precautionary 'may contain' clauses."""
    lowered = ingredients_text.lower()
    markers = ("may contain", "may also contain", "traces of", "processed in a facility")
    split_idx = len(ingredients_text)
    for marker in markers:
        idx = lowered.find(marker)
        if idx != -1 and idx < split_idx:
            split_idx = idx
    return ingredients_text[:split_idx], ingredients_text[split_idx:]


def _contains_term(normalized_haystack: str, term: str) -> bool:
    """Match a normalized term using whole-word boundaries to avoid false substrings."""
    norm_term = _normalize_text(term)
    if not norm_term or not normalized_haystack:
        return False
    pattern = rf"(?:^|\s){re.escape(norm_term)}(?:\s|$)"
    return re.search(pattern, normalized_haystack) is not None


def check_allergens(
    product: NormalizedProduct,
    user_allergies: list[dict[str, str]],
) -> dict[str, Any]:
    """Evaluate product allergen/ingredient declarations against user allergies."""
    has_allergen_data = bool(product.allergens or product.allergens_tags)
    has_ingredient_data = bool(product.ingredients_text or product.ingredients_tags)
    has_trace_data = bool(product.traces or product.traces_tags)

    if not user_allergies:
        status = (
            "no_user_allergies_configured"
            if (has_allergen_data or has_ingredient_data)
            else "insufficient_data"
        )
        return {
            "status": status,
            "has_sufficient_data": has_allergen_data or has_ingredient_data,
            "confirmed_matches": [],
            "possible_matches": [],
            "insufficient_data_warnings": (
                ["Product lacks ingredient and allergen declarations."]
                if not (has_allergen_data or has_ingredient_data)
                else []
            ),
            "limitation_note": CROSS_CONTAMINATION_NOTE,
        }

    if not has_allergen_data and not has_ingredient_data:
        return {
            "status": "insufficient_data",
            "has_sufficient_data": False,
            "confirmed_matches": [],
            "possible_matches": [],
            "insufficient_data_warnings": [
                "Product does not provide ingredient or allergen declarations. "
                "Allergen safety cannot be verified."
            ],
            "limitation_note": CROSS_CONTAMINATION_NOTE,
        }

    allergens_norm = _normalize_text(
        " ".join(filter(None, [product.allergens, " ".join(product.allergens_tags)]))
    )
    main_ing_raw, may_contain_raw = _split_may_contain(product.ingredients_text or "")
    ingredients_norm = _normalize_text(
        " ".join(filter(None, [main_ing_raw, " ".join(product.ingredients_tags)]))
    )
    precautionary_norm = _normalize_text(
        " ".join(
            filter(
                None,
                [product.traces, " ".join(product.traces_tags), may_contain_raw],
            )
        )
    )

    confirmed_matches: list[dict[str, Any]] = []
    possible_matches: list[dict[str, Any]] = []

    for allergy in user_allergies:
        key = _normalize_text(allergy["allergen_name"])
        display = allergy.get("display_name") or allergy["allergen_name"]
        severity = allergy.get("severity", "moderate")

        synonym_entry = ALLERGEN_SYNONYMS.get(key, {})
        direct_terms = list(dict.fromkeys([key, *synonym_entry.get("direct", [])]))
        derivative_terms = synonym_entry.get("derivatives", [])

        matched = False
        # 1. Check explicit allergen tags/declarations -> confirmed
        for term in direct_terms:
            if _contains_term(allergens_norm, term):
                confirmed_matches.append(
                    {
                        "allergen": display,
                        "severity": severity,
                        "classification": "confirmed_match",
                        "matched_term": term,
                        "source_field": "allergens",
                        "explanation": f"'{term}' is explicitly declared in product allergen information.",
                    }
                )
                matched = True
                break
        if matched:
            continue

        # 2. Check main ingredients list/tags -> confirmed
        for term in direct_terms:
            if _contains_term(ingredients_norm, term):
                confirmed_matches.append(
                    {
                        "allergen": display,
                        "severity": severity,
                        "classification": "confirmed_match",
                        "matched_term": term,
                        "source_field": "ingredients",
                        "explanation": f"'{term}' was found in the product ingredient list.",
                    }
                )
                matched = True
                break
        if matched:
            continue

        # 3. Check precautionary traces / may-contain -> possible
        for term in [*direct_terms, *derivative_terms]:
            if has_trace_data or may_contain_raw:
                if _contains_term(precautionary_norm, term):
                    possible_matches.append(
                        {
                            "allergen": display,
                            "severity": severity,
                            "classification": "possible_match",
                            "matched_term": term,
                            "source_field": "traces_or_precautionary",
                            "explanation": (
                                f"'{term}' appears in precautionary 'traces' or "
                                "'may contain' declarations."
                            ),
                        }
                    )
                    matched = True
                    break
        if matched:
            continue

        # 4. Check derivative terms in allergens or ingredients -> possible
        for term in derivative_terms:
            if _contains_term(allergens_norm, term) or _contains_term(ingredients_norm, term):
                possible_matches.append(
                    {
                        "allergen": display,
                        "severity": severity,
                        "classification": "possible_match",
                        "matched_term": term,
                        "source_field": "ingredients_derivative",
                        "explanation": (
                            f"Ingredient '{term}' may be derived from or related to '{display}'."
                        ),
                    }
                )
                break

    warnings: list[str] = []
    if not has_allergen_data:
        warnings.append(
            "Explicit allergen tags are missing; analysis relied only on available ingredient text."
        )
    if not has_ingredient_data:
        warnings.append(
            "Full ingredient list is missing; hidden or undeclared ingredients cannot be ruled out."
        )

    if confirmed_matches:
        overall_status = "confirmed_match"
    elif possible_matches:
        overall_status = "possible_match"
    elif warnings:
        overall_status = "partial_data_no_match_found"
    else:
        overall_status = "no_declared_match_found"

    return {
        "status": overall_status,
        "has_sufficient_data": has_allergen_data and has_ingredient_data,
        "confirmed_matches": confirmed_matches,
        "possible_matches": possible_matches,
        "insufficient_data_warnings": warnings,
        "limitation_note": CROSS_CONTAMINATION_NOTE,
    }
