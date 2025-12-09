from __future__ import annotations

from fastapi import FastAPI

from backend.app.api.v1.endpoints import chat, documents, eval, health
from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(
        title="AI Document Assistant",
        version="0.1.0",
        description="RAG-powered document assistant with agentic workflows.",
    )
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(eval.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    return app


app = create_app()
