"""
FastAPI application factory.

Called by uvicorn as: uvicorn api.app:create_app --factory
Using a factory (not a module-level app instance) means tests can
create isolated app instances without shared state.
"""
from __future__ import annotations

import logging
import logging.config

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from api.middleware.error_handler import domain_exception_handler
from api.routes import health, results, submissions, ai
from api.schemas.response import Envelope
from config.settings import settings
from domain.errors import CodeLensError


def create_app() -> FastAPI:
    _configure_logging()

    app = FastAPI(
        title="CodeLens AI",
        description="AST-based Python code quality analysis engine — Phase 1",
        version=settings.analyzer_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # ------------------------------------------------------------------
    # Exception handlers
    # ------------------------------------------------------------------

    # Domain errors → structured 4xx
    app.add_exception_handler(CodeLensError, domain_exception_handler)

    # Pydantic validation errors → consistent 422 envelope
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = exc.errors()
        message = "; ".join(
            f"{' → '.join(str(loc) for loc in e['loc'])}: {e['msg']}"
            for e in errors
        )
        return JSONResponse(
            status_code=422,
            content=Envelope.fail(
                code="REQUEST_VALIDATION_ERROR", message=message
            ).model_dump(),
        )

    # Catch-all for anything that slips through
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        return await domain_exception_handler(request, exc)

    # ------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------
    app.include_router(health.router)
    app.include_router(submissions.router)
    app.include_router(results.router)
    app.include_router(ai.router)

    return app


def _configure_logging() -> None:
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s %(levelname)-8s %(name)s  %(message)s",
                    "datefmt": "%Y-%m-%dT%H:%M:%S",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "stream": "ext://sys.stdout",
                }
            },
            "root": {
                "level": settings.log_level.upper(),
                "handlers": ["console"],
            },
        }
    )
