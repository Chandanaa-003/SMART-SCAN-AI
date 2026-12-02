"""Health profile, condition, and allergy management endpoints."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.health_profile import HealthProfile, UserAllergy, UserCondition
from app.models.user import User
from app.schemas.profile import (
    AllergyCreateRequest,
    AllergyResponse,
    ProfileResponse,
    ProfileUpdateRequest,
)

router = APIRouter(prefix="/api/profile", tags=["health-profile"])


def _build_profile_response(db: Session, user_id: int) -> ProfileResponse:
    """Load the user's profile, conditions, and allergies into a response object."""
    profile = db.scalar(
        select(HealthProfile).where(HealthProfile.user_id == user_id)
    )
    conditions = list(
        db.scalars(
            select(UserCondition.condition_code)
            .where(UserCondition.user_id == user_id)
            .order_by(UserCondition.id)
        )
    )
    allergies = list(
        db.scalars(
            select(UserAllergy)
            .where(UserAllergy.user_id == user_id)
            .order_by(UserAllergy.id)
        )
    )

    return ProfileResponse(
        conditions=conditions,
        allergies=[AllergyResponse.model_validate(item) for item in allergies],
        dietary_preferences=profile.dietary_preferences if profile else [],
        updated_at=profile.updated_at if profile else None,
    )


@router.get("", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    """Return the authenticated user's health profile, conditions, and allergies."""
    return _build_profile_response(db, current_user.id)


@router.put("", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    """Create or update the authenticated user's conditions and optional preferences."""
    now = datetime.now(timezone.utc)
    profile = db.scalar(
        select(HealthProfile).where(HealthProfile.user_id == current_user.id)
    )

    if profile is None:
        profile = HealthProfile(
            user_id=current_user.id,
            dietary_preferences=payload.dietary_preferences or [],
            updated_at=now,
        )
        db.add(profile)
    else:
        if payload.dietary_preferences is not None:
            profile.dietary_preferences = payload.dietary_preferences
        profile.updated_at = now

    # Replace conditions atomically without modifying user allergies.
    db.execute(
        delete(UserCondition).where(UserCondition.user_id == current_user.id)
    )
    for code in payload.conditions:
        db.add(UserCondition(user_id=current_user.id, condition_code=code))

    db.commit()
    return _build_profile_response(db, current_user.id)


@router.post(
    "/allergies",
    response_model=AllergyResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_allergy(
    payload: AllergyCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserAllergy:
    """Add a food allergy to the authenticated user's profile."""
    normalized_name = payload.allergen_name.lower()
    existing = db.scalar(
        select(UserAllergy).where(
            UserAllergy.user_id == current_user.id,
            UserAllergy.allergen_name == normalized_name,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This allergy is already in your profile.",
        )

    allergy = UserAllergy(
        user_id=current_user.id,
        allergen_name=normalized_name,
        display_name=payload.allergen_name,
        severity=payload.severity,
    )
    db.add(allergy)
    db.commit()
    db.refresh(allergy)
    return allergy


@router.delete(
    "/allergies/{allergy_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_allergy(
    allergy_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete an allergy owned by the authenticated user."""
    allergy = db.scalar(
        select(UserAllergy).where(
            UserAllergy.id == allergy_id,
            UserAllergy.user_id == current_user.id,
        )
    )
    if allergy is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Allergy not found.",
        )

    db.delete(allergy)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
