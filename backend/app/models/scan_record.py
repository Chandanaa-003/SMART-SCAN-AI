"""ScanRecord ORM model for storing personalized food scan reports."""

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import Date, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class ScanRecord(Base):
    """Persisted barcode scan and personalized health analysis report."""

    __tablename__ = "scan_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    barcode: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    product_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    brand: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    overall_category: Mapped[str] = mapped_column(String(32), nullable=False)
    estimated_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    analysis_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    extracted_expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    ocr_raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    scanned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
        nullable=False,
    )

    user = relationship("User", back_populates="scan_records")
