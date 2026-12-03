"""Scan history retrieval and deletion endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.scan_record import ScanRecord
from app.models.user import User
from app.schemas.scan import (
    HistoryListResponse,
    HistorySummaryItem,
    ScanReportResponse,
)

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=HistoryListResponse)
def list_scan_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HistoryListResponse:
    """List scan records belonging to the authenticated user (newest first)."""
    total = db.scalar(
        select(func.count())
        .select_from(ScanRecord)
        .where(ScanRecord.user_id == current_user.id)
    ) or 0

    rows = list(
        db.scalars(
            select(ScanRecord)
            .where(ScanRecord.user_id == current_user.id)
            .order_by(ScanRecord.scanned_at.desc(), ScanRecord.id.desc())
            .offset(offset)
            .limit(limit)
        )
    )

    items = [
        HistorySummaryItem(
            scan_id=row.id,
            barcode=row.barcode,
            product_name=row.product_name,
            brand=row.brand,
            image_url=row.image_url,
            overall_category=row.overall_category,
            estimated_score=row.estimated_score,
            extracted_expiry_date=row.extracted_expiry_date,
            scanned_at=row.scanned_at,
        )
        for row in rows
    ]
    return HistoryListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{scan_id}", response_model=ScanReportResponse)
def get_scan_detail(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScanReportResponse:
    """Return a single saved scan report owned by the authenticated user."""
    record = db.scalar(
        select(ScanRecord).where(
            ScanRecord.id == scan_id,
            ScanRecord.user_id == current_user.id,
        )
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan record not found.",
        )

    return ScanReportResponse(
        scan_id=record.id,
        scanned_at=record.scanned_at,
        extracted_expiry_date=record.extracted_expiry_date,
        **record.analysis_payload,
    )


@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan_record(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a scan record owned by the authenticated user."""
    record = db.scalar(
        select(ScanRecord).where(
            ScanRecord.id == scan_id,
            ScanRecord.user_id == current_user.id,
        )
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan record not found.",
        )

    try:
        db.delete(record)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return Response(status_code=status.HTTP_204_NO_CONTENT)
