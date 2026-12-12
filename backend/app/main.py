"""HOLOREVIEW FastAPI application entry point (Owner: Arya)."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as audit_router
from app.core.config import settings

app = FastAPI(
    title="HOLOREVIEW API",
    description="AI-powered Competitive Programming Problem Design, Difficulty Calibration & Editorial Auditor",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(audit_router)
