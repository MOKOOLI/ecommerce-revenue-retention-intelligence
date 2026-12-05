"""FastAPI entry point for the Commerce Intelligence platform.

The API intentionally exposes preview-only onboarding until verified identity,
workspace persistence and tenant-scoped repositories are implemented.
"""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.schemas.onboarding import (
    OnboardingPreviewRequest,
    OnboardingPreviewResponse,
)

APP_VERSION = "0.1.0"


def configured_origins() -> list[str]:
    """Read an explicit comma-separated CORS allowlist; never enable wildcard credentials."""
    raw = os.getenv("ALLOWED_ORIGINS", "")
    return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]


app = FastAPI(
    title="Commerce Intelligence API",
    summary="Revenue, retention and workspace intelligence service",
    description=(
        "Preview API foundation. Authentication and persisted multi-tenant "
        "workflows are intentionally not enabled yet."
    ),
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

origins = configured_origins()
if origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )


@app.get("/healthz", tags=["Operations"])
def healthz() -> dict[str, str]:
    """Liveness probe: confirms that the API process can answer requests."""
    return {"status": "ok", "service": "commerce-intelligence-api"}


@app.get("/readyz", tags=["Operations"])
def readyz() -> dict[str, Any]:
    """Readiness probe with explicit preview-mode dependency disclosure."""
    database_configured = bool(os.getenv("DATABASE_URL", "").strip())
    return {
        "status": "ready",
        "mode": "preview",
        "persistence": "configured_not_integrated" if database_configured else "disabled",
        "database_configured": database_configured,
        "authentication": "not_configured",
    }


@app.get("/api/v1/meta", tags=["Platform"])
def platform_meta() -> dict[str, str]:
    return {
        "name": "Commerce Intelligence",
        "version": APP_VERSION,
        "environment_mode": "preview",
        "authentication": "not_configured",
        "workspace_persistence": "disabled",
    }


@app.post(
    "/api/v1/onboarding/preview",
    response_model=OnboardingPreviewResponse,
    tags=["Onboarding"],
)
def preview_onboarding(
    payload: OnboardingPreviewRequest,
) -> OnboardingPreviewResponse:
    """Validate and normalize a setup brief without storing or transmitting it."""
    return OnboardingPreviewResponse(
        message=(
            "Setup brief validated in memory. No account or workspace was created, "
            "and no data was persisted."
        ),
        setup_brief=payload,
    )
