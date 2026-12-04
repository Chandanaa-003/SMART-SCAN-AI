"""In-memory expiry-date OCR endpoint."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.scan_record import ScanRecord
from app.models.user import User
from app.ocr.expiry_parser import OcrEngineUnavailableError, extract_expiry_date
from app.ocr.preprocessor import (
    ALLOWED_IMAGE_MIME_TYPES,
    InvalidImageUploadError,
    validate_and_preprocess_image,
)
from app.schemas.ocr import ExpiryOcrResponse

router = APIRouter(prefix="/api/ocr", tags=["ocr"])


@router.post("/expiry", response_model=ExpiryOcrResponse)
async def extract_expiry_from_image(
    file: UploadFile = File(...),
    scan_id: int | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExpiryOcrResponse:
    """Extract an expiry date from an uploaded package image in memory."""
    settings = get_settings()
    record: ScanRecord | None = None

    if scan_id is not None:
        record = db.scalar(
            select(ScanRecord).where(
                ScanRecord.id == scan_id,
                ScanRecord.user_id == current_user.id,
            )
        )
        if record is None:
            await file.close()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scan record not found.",
            )

    normalized_mime = (file.content_type or "").split(";")[0].strip().lower()
    if normalized_mime not in ALLOWED_IMAGE_MIME_TYPES:
        await file.close()
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file format. Please upload a JPEG, PNG, or WEBP image.",
        )

    max_bytes = settings.max_ocr_upload_bytes
    try:
        # Read at most max_bytes + 1 to reject oversized uploads before full buffering.
        image_bytes = await file.read(max_bytes + 1)
    finally:
        await file.close()

    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image file is empty.",
        )
    if len(image_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Uploaded image exceeds the maximum allowed size of {max_bytes // (1024 * 1024)} MB.",
        )

    variants = []
    try:
        variants = validate_and_preprocess_image(
            image_bytes=image_bytes,
            content_type=file.content_type,
            max_bytes=max_bytes,
        )
        result = extract_expiry_date(variants)
    except InvalidImageUploadError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except OcrEngineUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    finally:
        variants.clear()
        del image_bytes

    if record is not None:
        if result.extracted_date is not None:
            record.extracted_expiry_date = result.extracted_date
        if result.raw_text:
            record.ocr_raw_text = result.raw_text
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

    return ExpiryOcrResponse(
        extracted_date=result.extracted_date,
        date_precision=result.date_precision,
        status=result.status,
        days_until_expiry=result.days_until_expiry,
        raw_text=result.raw_text,
        confidence=result.confidence,
        warnings=result.warnings,
        note=result.note,
        scan_id=record.id if record is not None else None,
    )
