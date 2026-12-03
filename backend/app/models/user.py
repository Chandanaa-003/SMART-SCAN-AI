"""User ORM model."""

from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class User(Base):
    """Registered SmartScan AI user account."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    health_profile = relationship(
        "HealthProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    conditions = relationship(
        "UserCondition",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    allergies = relationship(
        "UserAllergy",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    scan_records = relationship(
        "ScanRecord",
        back_populates="user",
        cascade="all, delete-orphan",
    )
