"""Barcode scanning and personalized food health analysis endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.health_analysis.allergen_checker import check_allergens
from app.health_analysis.condition_analyzer import analyze_conditions
from app.health_analysis.rules import EDUCATIONAL_DISCLAIMER
from app.health_analysis.score_engine import (
    calculate_health_score,
    derive_overall_category,
)
from app.models.health_profile import UserAllergy, UserCondition
from app.models.scan_record import ScanRecord
from app.models.user import User
from app.schemas.scan import BarcodeScanRequest, ScanReportResponse
from app.services.openfoodfacts_service import (
    ExternalServiceError,
    ExternalServiceTimeoutError,
    InvalidBarcodeError,
    ProductNotFoundError,
    fetch_product_by_barcode,
)

router = APIRouter(prefix="/api/scan", tags=["scan"])


@router.post("/barcode", response_model=ScanReportResponse)
async def scan_barcode(
    payload: BarcodeScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScanReportResponse:
    """Fetch product from Open Food Facts, analyze for user profile, and save report."""
    try:
        product = await fetch_product_by_barcode(payload.barcode)
    except InvalidBarcodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except ExternalServiceTimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)
        ) from exc
    except ExternalServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)
        ) from exc

    conditions = list(
        db.scalars(
            select(UserCondition.condition_code)
            .where(UserCondition.user_id == current_user.id)
            .order_by(UserCondition.id)
        )
    )
    allergy_rows = list(
        db.scalars(
            select(UserAllergy)
            .where(UserAllergy.user_id == current_user.id)
            .order_by(UserAllergy.id)
        )
    )
    user_allergies = [
        {
            "allergen_name": row.allergen_name,
            "display_name": row.display_name,
            "severity": row.severity,
        }
        for row in allergy_rows
    ]

    allergen_analysis = check_allergens(product, user_allergies)
    condition_insights = analyze_conditions(product, conditions)
    health_score = calculate_health_score(product)
    overall_category = derive_overall_category(
        allergen_analysis, condition_insights, health_score
    )

    missing_data_warnings: list[str] = []
    if product.missing_fields:
        missing_data_warnings.append(
            "Missing product fields in Open Food Facts: "
            + ", ".join(product.missing_fields)
        )
    for warning in allergen_analysis["insufficient_data_warnings"]:
        if warning not in missing_data_warnings:
            missing_data_warnings.append(warning)

    analysis_payload = {
        "product": product.to_product_dict(),
        "nutrition": product.to_nutrition_dict(),
        "allergen_analysis": allergen_analysis,
        "condition_insights": condition_insights,
        "health_score": health_score,
        "missing_data_warnings": missing_data_warnings,
        "overall_category": overall_category,
        "disclaimer": EDUCATIONAL_DISCLAIMER,
    }

    record = ScanRecord(
        user_id=current_user.id,
        barcode=product.barcode,
        product_name=product.product_name,
        brand=product.brands,
        image_url=product.image_url,
        overall_category=overall_category,
        estimated_score=health_score["score"],
        analysis_payload=analysis_payload,
    )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise

    return ScanReportResponse(
        scan_id=record.id,
        scanned_at=record.scanned_at,
        extracted_expiry_date=record.extracted_expiry_date,
        **analysis_payload,
    )
