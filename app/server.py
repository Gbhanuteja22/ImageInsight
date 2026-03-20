"""
ImageInsight — Application Server

Creates the FastAPI app, mounts the static frontend, registers
API routes, and handles startup / shutdown lifecycle hooks.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.routes.api import router as api_router
from app.services import ocr_engine, vision_ai
from app.utils.config import STATIC_DIR, UPLOAD_DIR
from app.utils.file_handler import ensure_upload_dir


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Startup / shutdown logic."""
    # ── Startup ──────────────────────────────────────────────
    ensure_upload_dir()
    ocr_engine.init_extractor(languages=["en"])
    await vision_ai.startup()
    print("[ImageInsight] Ready — OCR engine loaded, VisionAI connected.")

    yield

    # ── Shutdown ─────────────────────────────────────────────
    await vision_ai.shutdown()
    print("[ImageInsight] Shut down gracefully.")


def create_app() -> FastAPI:
    """Application factory."""
    application = FastAPI(
        title="ImageInsight",
        description="AI-powered image text extraction and analysis",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS — allow the frontend to talk to the API
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    application.include_router(api_router)

    # Serve the frontend
    application.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @application.get("/")
    async def index():
        return FileResponse(str(STATIC_DIR / "index.html"))

    return application


app = create_app()
