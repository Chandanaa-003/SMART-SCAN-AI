"""Pydantic schemas for health profile, conditions, and allergies."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

ConditionCode = Literal[
    "diabetes",
    "high_blood_pressure",
    "high_cholesterol",
    "iron_deficiency",
    "kidney_disease",
]

SeverityLevel = Literal["mild", "moderate", "severe"]


class ProfileUpdateRequest(BaseModel):
    """Request payload for creating or updating the user's health profile."""

    conditions: list[ConditionCode] = Field(default_factory=list)
    dietary_preferences: list[str] | None = None

    @field_validator("conditions")
    @classmethod
    def deduplicate_conditions(cls, values: list[ConditionCode]) -> list[ConditionCode]:
        """Remove duplicate condition codes while preserving order."""
        return list(dict.fromkeys(values))

    @field_validator("dietary_preferences")
    @classmethod
    def sanitize_dietary_preferences(
        cls, values: list[str] | None
    ) -> list[str] | None:
        """Trim whitespace, drop empty entries, and deduplicate case-insensitively."""
        if values is None:
            return None
        seen: set[str] = set()
        cleaned: list[str] = []
        for item in values:
            trimmed = " ".join(item.strip().split())
            if not trimmed:
                continue
            key = trimmed.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(trimmed)
        return cleaned


class AllergyCreateRequest(BaseModel):
    """Request payload for adding a food allergy."""

    allergen_name: str = Field(..., min_length=1, max_length=120)
    severity: SeverityLevel = "moderate"

    @field_validator("allergen_name")
    @classmethod
    def sanitize_allergen_name(cls, value: str) -> str:
        """Normalize internal whitespace and reject blank allergen names."""
        cleaned = " ".join(value.strip().split())
        if not cleaned:
            raise ValueError("Allergen name cannot be blank.")
        return cleaned


class AllergyResponse(BaseModel):
    """Response schema for a stored user allergy."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    allergen_name: str
    display_name: str
    severity: SeverityLevel
    created_at: datetime


class ProfileResponse(BaseModel):
    """Response schema for the authenticated user's health profile."""

    conditions: list[ConditionCode]
    allergies: list[AllergyResponse]
    dietary_preferences: list[str]
    updated_at: datetime | None = None
