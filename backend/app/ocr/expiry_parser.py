"""Tesseract OCR runner and expiry-date parser."""

import calendar
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import re

import numpy as np
import pytesseract

from app.core.config import get_settings

EXPIRY_KEYWORDS_RE = re.compile(
    r"\b(?:EXPIRY|EXPIRES|EXP\.?|USE\s+BY|BEST\s+BEFORE|BBE|BB|SELL\s+BY|VALID\s+UNTIL)\b",
    re.IGNORECASE,
)
MFG_KEYWORDS_RE = re.compile(
    r"\b(?:MFG|MFD|MANUFACTURED|PACKED|PKD|PROD(?:UCTION)?)\b",
    re.IGNORECASE,
)

ISO_DATE_RE = re.compile(r"\b(\d{4})[./-](\d{1,2})[./-](\d{1,2})\b")
DMY_OR_MDY_RE = re.compile(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b")
MONTH_YEAR_RE = re.compile(r"\b(\d{1,2})[./-](\d{4})\b")

OCR_NOTE = "OCR results may contain errors. Always verify the printed date on the package."


class OcrEngineUnavailableError(RuntimeError):
    """Raised when the Tesseract OCR system executable is unavailable."""


@dataclass
class ExpiryOcrResult:
    """Structured result from expiry-date OCR parsing."""

    extracted_date: date | None
    date_precision: str
    status: str
    days_until_expiry: int | None
    raw_text: str
    confidence: str
    warnings: list[str]
    note: str = OCR_NOTE


def _run_tesseract_on_variants(
    variants: list[np.ndarray],
    ocr_func: Callable[[np.ndarray], str] | None = None,
) -> list[str]:
    """Run Tesseract OCR on each preprocessed image variant."""
    if ocr_func is not None:
        return [ocr_func(img) for img in variants]

    settings = get_settings()
    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    texts: list[str] = []
    try:
        for img in variants:
            text = pytesseract.image_to_string(img, config="--psm 6")
            if text and text.strip():
                texts.append(text.strip())
    except pytesseract.TesseractNotFoundError as exc:
        raise OcrEngineUnavailableError(
            "Tesseract OCR executable is not installed or not configured."
        ) from exc
    return texts


def _classify_date(
    extracted: date,
    precision: str,
    today: date,
) -> tuple[str, int | None]:
    """Classify expiry status relative to today's UTC date."""
    if extracted < today:
        status = "expired"
    elif extracted <= today + timedelta(days=30):
        status = "expiring_soon"
    else:
        status = "valid"

    days_until = (extracted - today).days if precision == "exact" else None
    return status, days_until


def parse_expiry_from_text(
    raw_text: str,
    today: date | None = None,
) -> ExpiryOcrResult:
    """Parse and validate an expiry date from OCR-extracted text."""
    ref_today = today or datetime.now(timezone.utc).date()
    cleaned_raw = "\n".join(line.strip() for line in raw_text.splitlines() if line.strip())
    if not cleaned_raw:
        return ExpiryOcrResult(
            extracted_date=None,
            date_precision="none",
            status="unreadable",
            days_until_expiry=None,
            raw_text="",
            confidence="low",
            warnings=["No readable text could be extracted from the image."],
        )

    warnings: list[str] = []
    ambiguous_found = False

    for line in cleaned_raw.splitlines():
        has_expiry_kw = bool(EXPIRY_KEYWORDS_RE.search(line))
        has_mfg_kw = bool(MFG_KEYWORDS_RE.search(line))

        # Skip lines that clearly describe manufacturing/packing dates without an expiry label.
        if has_mfg_kw and not has_expiry_kw:
            continue

        # 1. ISO format: YYYY-MM-DD / YYYY/MM/DD / YYYY.MM.DD
        for match in ISO_DATE_RE.finditer(line):
            year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
            if not (2000 <= year <= 2099):
                continue
            try:
                parsed = date(year, month, day)
            except ValueError:
                warnings.append(f"Ignored invalid calendar date '{match.group(0)}'.")
                continue
            status, days = _classify_date(parsed, "exact", ref_today)
            return ExpiryOcrResult(
                extracted_date=parsed,
                date_precision="exact",
                status=status,
                days_until_expiry=days,
                raw_text=cleaned_raw,
                confidence="high" if has_expiry_kw else "medium",
                warnings=warnings,
            )

        # 2. DD/MM/YYYY (or ambiguous MM/DD/YYYY)
        for match in DMY_OR_MDY_RE.finditer(line):
            first, second, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
            if not (2000 <= year <= 2099):
                continue

            if first <= 12 and second <= 12 and first != second:
                ambiguous_found = True
                warnings.append(
                    f"Ambiguous date format '{match.group(0)}' (could be DD/MM/YYYY or MM/DD/YYYY)."
                )
                continue

            # If first > 12, it must be DD/MM/YYYY; if first == second, unambiguous.
            if first > 12 or first == second:
                day, month = first, second
            else:
                # second > 12 (MM/DD/YYYY) — reject silent guessing unless clearly DD/MM
                ambiguous_found = True
                warnings.append(
                    f"Ambiguous or non-DD/MM date '{match.group(0)}' could not be safely interpreted."
                )
                continue

            try:
                parsed = date(year, month, day)
            except ValueError:
                warnings.append(f"Ignored invalid calendar date '{match.group(0)}'.")
                continue

            status, days = _classify_date(parsed, "exact", ref_today)
            return ExpiryOcrResult(
                extracted_date=parsed,
                date_precision="exact",
                status=status,
                days_until_expiry=days,
                raw_text=cleaned_raw,
                confidence="high" if has_expiry_kw else "medium",
                warnings=warnings,
            )

        # 3. Month/Year format: MM/YYYY (only when expiry context is clear or unambiguous)
        for match in MONTH_YEAR_RE.finditer(line):
            # Avoid matching the tail of a DD/MM/YYYY string
            start_idx = match.start()
            if start_idx > 0 and line[start_idx - 1] in "./-":
                continue
            month, year = int(match.group(1)), int(match.group(2))
            if not (1 <= month <= 12 and 2000 <= year <= 2099):
                continue
            if not has_expiry_kw:
                ambiguous_found = True
                warnings.append(
                    f"Month/year '{match.group(0)}' found without an expiry label (e.g., EXP or BB)."
                )
                continue

            last_day = calendar.monthrange(year, month)[1]
            parsed = date(year, month, last_day)
            status, _ = _classify_date(parsed, "month", ref_today)
            warnings.append(
                "Only month and year were printed; exact day precision is unavailable."
            )
            return ExpiryOcrResult(
                extracted_date=parsed,
                date_precision="month",
                status=status,
                days_until_expiry=None,
                raw_text=cleaned_raw,
                confidence="medium",
                warnings=warnings,
            )

    if ambiguous_found and not warnings:
        warnings.append("Detected date format was ambiguous.")
    if not warnings:
        warnings.append("No reliable expiry date pattern was found in the extracted text.")

    return ExpiryOcrResult(
        extracted_date=None,
        date_precision="none",
        status="unreadable",
        days_until_expiry=None,
        raw_text=cleaned_raw,
        confidence="low",
        warnings=warnings,
    )


def extract_expiry_date(
    variants: list[np.ndarray],
    ocr_func: Callable[[np.ndarray], str] | None = None,
    today: date | None = None,
) -> ExpiryOcrResult:
    """Run OCR across preprocessed variants and return the best parsed expiry result."""
    texts = _run_tesseract_on_variants(variants, ocr_func=ocr_func)
    if not texts:
        return ExpiryOcrResult(
            extracted_date=None,
            date_precision="none",
            status="unreadable",
            days_until_expiry=None,
            raw_text="",
            confidence="low",
            warnings=["OCR did not detect any readable text in the image."],
        )

    best_unreadable: ExpiryOcrResult | None = None
    for text in texts:
        result = parse_expiry_from_text(text, today=today)
        if result.extracted_date is not None:
            return result
        if best_unreadable is None:
            best_unreadable = result

    assert best_unreadable is not None
    return best_unreadable
