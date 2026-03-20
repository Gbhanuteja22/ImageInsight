"""
ImageInsight — Vision AI Service

Handles image description and auto-structuring through a remote
VLM endpoint (Google Colab via ngrok). Falls back to OCR + local
Ollama LLM when the cloud endpoint is unavailable.
"""

from pathlib import Path
from typing import Optional

import httpx

from app.utils.config import LLM_MODEL, MOCK_MODE, OLLAMA_URL, VLM_ENDPOINT
from app.services.ocr_engine import get_extractor

# ── Mock responses ───────────────────────────────────────────────
_MOCK_DESCRIPTION = (
    "ImageInsight Demo — Image Description\n\n"
    "This is a sample description generated in Mock Mode.\n"
    "In production, the Vision Language Model analyses the image\n"
    "and produces a detailed natural-language description.\n\n"
    "Toggle Mock Mode off in settings to use the real VLM."
)

_MOCK_STRUCTURE = (
    "ImageInsight Demo — Structured Data\n\n"
    "| Column A | Column B | Column C |\n"
    "|----------|----------|----------|\n"
    "| Sample 1 | Data     | 42       |\n"
    "| Sample 2 | Info     | 87       |\n\n"
    "This sample table is shown in Mock Mode.\n"
    "Toggle it off to analyse real images."
)


class _RemoteVLM:
    """Async client that talks to the Colab-hosted VLM."""

    def __init__(self, base_url: str):
        self._url = base_url.rstrip("/")

    async def is_available(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(f"{self._url}/health")
                return resp.status_code == 200
        except Exception:
            return False

    async def run(self, image_path: Path, task: str) -> str:
        async with httpx.AsyncClient(timeout=180) as client:
            with open(image_path, "rb") as fh:
                resp = await client.post(
                    f"{self._url}/analyze",
                    files={"file": fh},
                    data={"task_type": task},
                )
        if resp.status_code != 200:
            raise RuntimeError(f"VLM returned {resp.status_code}: {resp.text}")
        return resp.json()["output"]


class _LocalLLM:
    """Async client for the locally running Ollama instance."""

    def __init__(self, base_url: str):
        self._url = base_url.rstrip("/")
        self._http: Optional[httpx.AsyncClient] = None

    async def open(self) -> None:
        if self._http is None:
            self._http = httpx.AsyncClient(base_url=self._url, timeout=120)

    async def close(self) -> None:
        if self._http:
            await self._http.aclose()
            self._http = None

    async def generate(self, prompt: str, model: str = "") -> str:
        if self._http is None:
            await self.open()
        payload = {"model": model or LLM_MODEL, "prompt": prompt, "stream": False}

        try:
            resp = await self._http.post("/api/generate", json=payload)
        except httpx.RequestError as exc:
            raise RuntimeError(f"Cannot reach Ollama at {self._url}: {exc}") from exc

        if resp.status_code != 200:
            raise RuntimeError(f"Ollama error ({resp.status_code}): {resp.text[:400]}")

        text = (resp.json().get("response") or "").strip()
        if not text:
            raise RuntimeError("Ollama returned an empty response")
        return text


# ── Public singletons ────────────────────────────────────────────
_vlm = _RemoteVLM(VLM_ENDPOINT)
_llm = _LocalLLM(OLLAMA_URL)


async def startup() -> None:
    """Open persistent connections (called once by the app)."""
    await _llm.open()


async def shutdown() -> None:
    """Gracefully close connections."""
    await _llm.close()


# ── Public API ───────────────────────────────────────────────────

async def describe(image_path: Path) -> str:
    """Return a natural-language description of the image."""
    if MOCK_MODE:
        return _MOCK_DESCRIPTION

    # 1) Try the cloud VLM
    if await _vlm.is_available():
        try:
            return await _vlm.run(image_path, task="text")
        except Exception as exc:
            print(f"[ImageInsight] VLM failed, falling back: {exc}")

    # 2) OCR + local LLM fallback
    extractor = get_extractor()
    if extractor is None:
        raise RuntimeError("OCR engine not initialised — cannot fall back.")
    text = extractor.extract(image_path)
    if not text.strip():
        return "No readable content detected in the image."

    prompt = f"Explain this text clearly:\n{text}"
    return await _llm.generate(prompt)


async def structure(image_path: Path) -> str:
    """Auto-detect whether the image is a table or diagram and
    return a structured representation."""
    if MOCK_MODE:
        return _MOCK_STRUCTURE

    # 1) Try the cloud VLM
    if await _vlm.is_available():
        try:
            return await _vlm.run(image_path, task="auto")
        except Exception as exc:
            print(f"[ImageInsight] VLM structure failed, falling back: {exc}")

    # 2) OCR + local LLM fallback
    extractor = get_extractor()
    if extractor is None:
        raise RuntimeError("OCR engine not initialised — cannot fall back.")
    text = extractor.extract(image_path)
    if not text.strip():
        return "No readable content found in the image."

    prompt = (
        "You are an expert data structurer. Analyse the text below.\n"
        "- If it looks like a table, output a JSON object with 'columns' and 'rows'.\n"
        "- If it looks like a process or hierarchy, output a Markdown bullet list.\n"
        "- Output ONLY the structured data.\n\n"
        f"Text:\n{text}"
    )
    return await _llm.generate(prompt)
