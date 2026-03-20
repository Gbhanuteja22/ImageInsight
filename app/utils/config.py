"""
ImageInsight — Application Configuration

Central settings for the entire application. Supports environment
variable overrides and a MOCK_MODE toggle for low-spec systems.
"""

import os
from pathlib import Path


# ── Paths ────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = ROOT_DIR / "data"
STATIC_DIR = ROOT_DIR / "static"

# ── Mock Mode ────────────────────────────────────────────────────
# When True, skips heavy OCR / VLM and returns sample outputs.
# Great for demos or machines without a GPU.
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() in ("1", "true", "yes")

# ── Ollama (local LLM fallback) ─────────────────────────────────
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:1.5b")

# ── Cloud VLM (Google Colab via ngrok) ───────────────────────────
VLM_ENDPOINT = os.getenv(
    "VLM_ENDPOINT",
    "https://your-ngrok-url.ngrok-free.app/",
)

# ── Image Processing ────────────────────────────────────────────
MAX_IMAGE_WIDTH = int(os.getenv("MAX_IMAGE_WIDTH", "1920"))
JPEG_QUALITY = int(os.getenv("JPEG_QUALITY", "85"))
