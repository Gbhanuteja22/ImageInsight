"""
ImageInsight — API Routes

Every endpoint the frontend talks to. Prefixed with ``/api``.
"""

import datetime
from typing import Any

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services import ocr_engine, vision_ai, text_analyzer, image_processor
from app.utils.config import UPLOAD_DIR
from app.utils.file_handler import generate_filename, save_upload

router = APIRouter(prefix="/api")

# ── In-memory history store ──────────────────────────────────────
_history: list[dict[str, Any]] = []
_MAX_HISTORY = 50


def _add_history(mode: str, filename: str, preview: str) -> None:
    entry = {
        "id": len(_history) + 1,
        "mode": mode,
        "filename": filename,
        "preview": preview[:120],
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    _history.insert(0, entry)
    if len(_history) > _MAX_HISTORY:
        _history.pop()


# ── OCR endpoint ─────────────────────────────────────────────────

@router.post("/ocr")
async def run_ocr(file: UploadFile = File(...)):
    """Extract text from an uploaded image using EasyOCR."""
    _validate_image(file)

    extractor = ocr_engine.get_extractor()
    if extractor is None:
        raise HTTPException(500, "OCR engine not initialised.")

    dest = _save(file, "ocr")

    # Pre-process for speed
    image_processor.optimize_for_ocr(dest)

    try:
        text = extractor.extract(dest)
    except RuntimeError as exc:
        raise HTTPException(500, str(exc))

    _add_history("OCR", file.filename or "image", text)
    return {"text": text}


# ── Describe endpoint ────────────────────────────────────────────

@router.post("/describe")
async def run_describe(file: UploadFile = File(...)):
    """Generate a natural-language description of the image."""
    _validate_image(file)
    dest = _save(file, "desc")
    image_processor.optimize_for_ocr(dest)

    try:
        description = await vision_ai.describe(dest)
    except RuntimeError as exc:
        raise HTTPException(500, str(exc))

    _add_history("Describe", file.filename or "image", description)
    return {"description": description}


# ── Structure endpoint ───────────────────────────────────────────

@router.post("/structure")
async def run_structure(file: UploadFile = File(...)):
    """Auto-structure image data into a table or mind map."""
    _validate_image(file)
    dest = _save(file, "struct")
    image_processor.optimize_for_ocr(dest)

    try:
        result = await vision_ai.structure(dest)
    except RuntimeError as exc:
        raise HTTPException(500, str(exc))

    _add_history("Structure", file.filename or "image", result)
    return {"result": result}


# ── Text analysis endpoint ───────────────────────────────────────

@router.post("/analyze")
async def run_analysis(file: UploadFile = File(...)):
    """Run OCR + word-frequency analysis on the image."""
    _validate_image(file)

    extractor = ocr_engine.get_extractor()
    if extractor is None:
        raise HTTPException(500, "OCR engine not initialised.")

    dest = _save(file, "analyze")
    image_processor.optimize_for_ocr(dest)

    try:
        text = extractor.extract(dest)
    except RuntimeError as exc:
        raise HTTPException(500, str(exc))

    freq = text_analyzer.word_frequency(text)
    _add_history("Analyze", file.filename or "image", text)
    return {"text": text, "frequency": freq}


# ── History endpoints ────────────────────────────────────────────

@router.get("/history")
async def get_history():
    return {"history": _history}


@router.delete("/history")
async def clear_history():
    _history.clear()
    return {"status": "cleared"}


# ── Helpers ──────────────────────────────────────────────────────

def _validate_image(file: UploadFile) -> None:
    ct = file.content_type or ""
    if not ct.startswith("image/"):
        raise HTTPException(400, "Only image files are accepted.")


def _save(file: UploadFile, prefix: str):
    name = generate_filename(prefix, file.filename or "upload.png")
    dest = UPLOAD_DIR / name
    try:
        save_upload(file, dest)
    finally:
        file.file.close()
    return dest
