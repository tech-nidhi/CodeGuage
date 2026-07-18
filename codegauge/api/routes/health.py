"""
Health check route.

GET /v1/health — liveness + readiness probe
"""
from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from api.schemas.response import Envelope, HealthData
from config.settings import settings
from engine.pipeline import get_registered_analyzers
from repository.db import check_connection

router = APIRouter(tags=["health"])


@router.get(
    "/v1/health",
    response_model=Envelope[HealthData],
    summary="Service health check",
)
def health_check() -> JSONResponse:
    """
    Returns 200 if the service is up and the database is reachable.
    Returns 503 if the database is unreachable (service is degraded).
    """
    db_ok = check_connection()
    overall_status = "ok" if db_ok else "degraded"
    http_status = 200 if db_ok else 503

    payload = Envelope.ok(
        HealthData(
            status=overall_status,
            db="ok" if db_ok else "unreachable",
            version=settings.analyzer_version,
            registered_analyzers=get_registered_analyzers(),
        )
    )

    return JSONResponse(status_code=http_status, content=payload.model_dump())
