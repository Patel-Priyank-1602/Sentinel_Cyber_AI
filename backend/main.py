"""
Sentinel AI — FastAPI Backend
AI-Powered Multimodal Scam & Phishing Detection
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import scan_router
from core.config import settings
from ml.phishing_model import get_classifier


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Preload ML classifier at startup so first request is instant
    get_classifier()
    yield


app = FastAPI(
    title="Sentinel AI API",
    description="AI-powered multimodal scam and phishing detection API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(scan_router, prefix="/api")


@app.get("/")
async def root():
    return {
        "name": "Sentinel AI API",
        "version": "1.0.0",
        "status": "operational",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/health")
async def health():
    clf = get_classifier()
    return {
        "status": "healthy",
        "ai_engine": "active" if clf.is_trained else "fallback",
        "model_source": clf.model_source,
    }
