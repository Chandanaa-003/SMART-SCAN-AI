"""Pydantic schemas for expiry-date OCR endpoint."""

from datetime import date
from typing import Literal
from pydantic import BaseModel


class ExpiryOcrResponse(BaseModel):
    """Structured response for expiry-date extraction."""

    extracted_date: date | None
    date_precision: Literal["exact", "month", "none"]
    status: Literal["expired", "expiring_soon", "valid", "unreadable"]
    days_until_expiry: int | None
    raw_text: str
    confidence: Literal["high", "medium", "low"]
    warnings: list[str]
    note: str
    scan_id: int | None = None
