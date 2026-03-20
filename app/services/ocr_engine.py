"""
ImageInsight — OCR Engine

Wraps EasyOCR to extract text from images. Initialised once at
startup and reused across requests. Supports mock mode for demos.
"""

from pathlib import Path
from typing import Optional

import easyocr

from app.utils.config import MOCK_MODE

_MOCK_OUTPUT = (
    "ImageInsight Demo Output\n\n"
    "This is sample extracted text returned in Mock Mode.\n"
    "In production, EasyOCR analyses the uploaded image and\n"
    "returns every detected line of text.\n\n"
    "Toggle Mock Mode off in settings to use real OCR."
)


class TextExtractor:
    """EasyOCR-backed text extraction service."""

    def __init__(self, languages: Optional[list[str]] = None):
        langs = languages or ["en"]
        # gpu=False guarantees it runs on any machine
        self._reader = easyocr.Reader(langs, gpu=False)

    def extract(self, image_path: Path) -> str:
        """
        Run OCR on the given image and return all detected text
        joined by newlines.
        """
        if MOCK_MODE:
            return _MOCK_OUTPUT

        try:
            results = self._reader.readtext(str(image_path), detail=0)
            lines = [line.strip() for line in results if line and line.strip()]
            return "\n".join(lines)
        except Exception as exc:
            raise RuntimeError(f"OCR processing failed: {exc}") from exc


# ── Singleton ────────────────────────────────────────────────────
_instance: Optional[TextExtractor] = None


def init_extractor(languages: Optional[list[str]] = None) -> TextExtractor:
    """Create the global TextExtractor (called once at startup)."""
    global _instance
    _instance = TextExtractor(languages=languages)
    return _instance


def get_extractor() -> Optional[TextExtractor]:
    """Retrieve the global TextExtractor instance."""
    return _instance
