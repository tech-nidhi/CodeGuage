"""
Global exception handler middleware.

Maps domain exceptions → structured HTTP responses using the Envelope schema.
No domain error ever surfaces as a raw 500 with a stack trace to the client.
"""
from __future__ import annotations

import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from api.schemas.response import Envelope
from domain.errors import (
    NotFoundError,
    ParseError,
    SubmissionNotReadyError,
    ValidationError,
    LanguageNotSupportedError,
)

logger = logging.getLogger(__name__)


async def domain_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for known domain exceptions. Returns a 4xx Envelope."""
    if isinstance(exc, LanguageNotSupportedError):
        return JSONResponse(
            status_code=400,
            content=Envelope.fail(
                code="LANGUAGE_NOT_SUPPORTED", message=exc.message
            ).model_dump(),
        )

    if isinstance(exc, NotFoundError):
        return JSONResponse(
            status_code=404,
            content=Envelope.fail(code="NOT_FOUND", message=exc.message).model_dump(),
        )

    if isinstance(exc, SubmissionNotReadyError):
        return JSONResponse(
            status_code=409,
            content=Envelope.fail(
                code="SUBMISSION_NOT_READY", message=exc.message
            ).model_dump(),
        )

    if isinstance(exc, ParseError):
        msg = exc.message
        if exc.line:
            msg += f" (line {exc.line})"
        return JSONResponse(
            status_code=422,
            content=Envelope.fail(code="PARSE_ERROR", message=msg).model_dump(),
        )

    if isinstance(exc, ValidationError):
        return JSONResponse(
            status_code=422,
            content=Envelope.fail(code="VALIDATION_ERROR", message=exc.message).model_dump(),
        )

    # Unhandled — log and return generic 500
    logger.exception("Unhandled exception for %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=Envelope.fail(
            code="INTERNAL_ERROR",
            message="An unexpected error occurred. Please try again.",
        ).model_dump(),
    )
