"""Documented general nutrition reference thresholds and safety disclaimers."""

EDUCATIONAL_DISCLAIMER = (
    "Informational and educational nutrition analysis only. SmartScan AI does not "
    "provide medical diagnosis, clinical advice, or treatment. Always verify physical "
    "product labels and consult a qualified healthcare professional for personal "
    "dietary or medical guidance."
)

CROSS_CONTAMINATION_NOTE = (
    "Allergen detection relies on available Open Food Facts declarations and cannot "
    "guarantee the absence of allergens or manufacturing cross-contamination."
)

# Reference: UK Food Standards Agency (FSA) / NHS front-of-pack nutrition criteria (per 100g)
# and WHO / FDA general nutrition reference guidance.
NUTRITION_THRESHOLDS = {
    "sugars_g": {
        "low_max": 5.0,
        "high_min": 22.5,
        "source": "UK FSA / NHS front-of-pack traffic light reference (per 100g)",
    },
    "saturated_fat_g": {
        "low_max": 1.5,
        "high_min": 5.0,
        "source": "UK FSA / NHS front-of-pack traffic light reference (per 100g)",
    },
    "trans_fat_g": {
        "low_max": 0.1,
        "high_min": 0.5,
        "source": "WHO trans-fatty acid reduction guidance (per 100g)",
    },
    "sodium_mg": {
        "low_max": 120.0,
        "high_min": 600.0,
        "source": "UK FSA / NHS salt-sodium reference (120mg low, 600mg high per 100g)",
    },
    "fiber_g": {
        "source_min": 3.0,
        "high_min": 6.0,
        "source": "Codex / EU nutrition claim reference (>=3g source of fibre, >=6g high fibre per 100g)",
    },
    "proteins_g": {
        "notable_min": 10.0,
        "source": "General nutrition label reference (>=10g/100g notable protein source)",
    },
    "carbohydrates_g": {
        "moderate_max": 25.0,
        "high_min": 45.0,
        "source": "General macronutrient density reference (per 100g)",
    },
}
