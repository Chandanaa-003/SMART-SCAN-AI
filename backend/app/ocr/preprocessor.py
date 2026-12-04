"""In-memory image validation and OpenCV preprocessing for expiry-date OCR."""

import cv2
import numpy as np

ALLOWED_IMAGE_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_DIMENSION = 8000


class InvalidImageUploadError(ValueError):
    """Raised when an uploaded image fails validation or decoding."""


def validate_and_preprocess_image(
    image_bytes: bytes,
    content_type: str | None,
    max_bytes: int,
) -> list[np.ndarray]:
    """Validate uploaded image bytes in memory and produce preprocessed variants."""
    if not image_bytes:
        raise InvalidImageUploadError("Uploaded image file is empty.")

    if len(image_bytes) > max_bytes:
        raise InvalidImageUploadError(
            f"Uploaded image exceeds the maximum allowed size of {max_bytes // (1024 * 1024)} MB."
        )

    normalized_mime = (content_type or "").split(";")[0].strip().lower()
    if normalized_mime not in ALLOWED_IMAGE_MIME_TYPES:
        raise InvalidImageUploadError(
            "Unsupported image format. Please upload a JPEG, PNG, or WEBP image."
        )

    np_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    decoded = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
    if decoded is None or decoded.size == 0:
        raise InvalidImageUploadError(
            "Unable to decode image. The file may be corrupted or not a valid image."
        )

    height, width = decoded.shape[:2]
    if height <= 0 or width <= 0 or height > MAX_IMAGE_DIMENSION or width > MAX_IMAGE_DIMENSION:
        raise InvalidImageUploadError("Image dimensions are invalid or too large.")

    gray = cv2.cvtColor(decoded, cv2.COLOR_BGR2GRAY)
    if min(height, width) < 350:
        gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)

    # Variant 1: Denoised + Otsu binary threshold
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)
    _, otsu = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Variant 2: Adaptive Gaussian threshold (handles uneven lighting)
    adaptive = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )

    # Variant 3: CLAHE contrast-enhanced grayscale (helps with faint dot-matrix prints)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)

    return [otsu, adaptive, clahe]
