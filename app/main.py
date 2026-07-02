"""FastAPI application entry point (M2). Integrates all modules."""

import sys
from pathlib import Path

# Ensure app directory is on path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import router
from app.observability.logger import logger
from app.database import db

# Create application
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="A production-grade AI healthcare assistant combining RAG, Agents, MCP, Memory, Guardrails, and Observability.",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)

# Register system prompt in prompt registry
db.register_prompt(
    "medical_system_prompt",
    "1.0.0",
    "Medical AI assistant system prompt with safety rules",
    settings.llm_model,
)


@app.on_event("startup")
async def startup():
    """Initialize application on startup."""
    settings.ensure_dirs()
    logger.info(
        "{app} started | model={model} | groq_key={'✅' if settings.has_groq_key else '❌'}",
        app=settings.app_name,
        model=settings.llm_model,
    )


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown."""
    logger.info("{app} shutting down", app=settings.app_name)


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "app": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "chat": "POST /api/chat",
    }