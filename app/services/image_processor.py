"""
ImageInsight — Image Processor

Pre-processes images before OCR to improve speed on lower-spec
machines. Resizes oversized images while preserving aspect ratio.
"""

from pathlib import Path

from PIL import Image

from app.utils.config import MAX_IMAGE_WIDTH, JPEG_QUALITY


def optimize_for_ocr(image_path: Path) -> Path:
    """
    Resize the image if its width exceeds MAX_IMAGE_WIDTH.
    Overwrites the file in-place and returns the same path.
    """
    try:
        with Image.open(image_path) as img:
            width, height = img.size

            if width <= MAX_IMAGE_WIDTH:
                return image_path

            ratio = MAX_IMAGE_WIDTH / width
            new_size = (MAX_IMAGE_WIDTH, int(height * ratio))
            resized = img.resize(new_size, Image.LANCZOS)

            # Save as the same format; fall back to JPEG
            fmt = img.format or "JPEG"
            save_kwargs = {}
            if fmt.upper() in ("JPEG", "JPG"):
                save_kwargs["quality"] = JPEG_QUALITY

            resized.save(image_path, format=fmt, **save_kwargs)

    except Exception:
        # If resizing fails, just use the original
        pass

    return image_path
