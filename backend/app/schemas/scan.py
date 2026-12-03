"""Pydantic schemas for barcode scanning and scan history."""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class BarcodeScanRequest(BaseModel):
    """Request payload for scanning a product barcode."""

    barcode: str = Field(..., min_length=8, max_length=20)

    @field_validator("barcode")
    @classmethod
    def clean_barcode(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit() or not (8 <= len(cleaned) <= 14):
            raise ValueError("Barcode must be an 8 to 14 digit numeric code.")
        return cleaned


class ScanReportResponse(BaseModel):
    """Complete personalized product health report."""

    scan_id: int
    scanned_at: datetime
    product: dict[str, Any]
    nutrition: dict[str, Any]
    allergen_analysis: dict[str, Any]
    condition_insights: dict[str, Any]
    health_score: dict[str, Any]
    missing_data_warnings: list[str]
    overall_category: str
    extracted_expiry_date: date | None = None
    disclaimer: str


class HistorySummaryItem(BaseModel):
    """Summary item returned in paginated scan history."""

    scan_id: int
    barcode: str
    product_name: str | None
    brand: str | None
    image_url: str | None
    overall_category: str
    estimated_score: int | None
    extracted_expiry_date: date | None = None
    scanned_at: datetime


class HistoryListResponse(BaseModel):
    """Paginated scan history response."""

    items: list[HistorySummaryItem]
    total: int
    limit: int
    offset: int
