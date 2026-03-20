"""
ImageInsight — File Handling Utilities

Helpers for saving uploads, reading files, and encoding images.
"""

import base64
import os
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.utils.config import UPLOAD_DIR


def ensure_upload_dir() -> None:
    """Create the upload directory if it doesn't exist."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_extension(filename: str) -> str:
    """Extract the file extension, defaulting to .png."""
    ext = os.path.splitext(filename)[1].lower()
    return ext if ext else ".png"


def generate_filename(prefix: str, original_name: str) -> str:
    """Generate a unique filename with a prefix."""
    ext = get_extension(original_name)
    return f"{prefix}-{uuid.uuid4().hex[:12]}{ext}"


def save_upload(upload: UploadFile, destination: Path) -> None:
    """Persist an uploaded file to disk."""
    with destination.open("wb") as buffer:
        shutil.copyfileobj(upload.file, buffer)


def read_as_base64(image_path: Path) -> str:
    """Read an image file and return its base64-encoded string."""
    with image_path.open("rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
