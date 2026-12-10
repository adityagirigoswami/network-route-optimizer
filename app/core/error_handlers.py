"""Translation of exceptions into HTTP responses."""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppError

logger = logging.getLogger(__name__)

_LOCATIONS = frozenset({"body", "query", "path", "header", "cookie"})


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": HTTPStatus(exc.status_code).phrase,
            "details": {"message": exc.message},
        },
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    details: dict[str, str] = {}
    for error in exc.errors():
        field = ".".join(
            str(part) for part in error["loc"] if part not in _LOCATIONS
        )
        msg = error["msg"].removeprefix("Value error, ")
        details.setdefault(field or "non_field_errors", msg)
    return JSONResponse(
        status_code=400,
        content={"error": "Validation failed", "details": details},
    )


async def http_error_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    phrase = HTTPStatus(exc.status_code).phrase
    if exc.detail and exc.detail != phrase:
        message = exc.detail
    elif exc.status_code == HTTPStatus.METHOD_NOT_ALLOWED:
        message = f"{request.method} is not allowed on {request.url.path}"
    else:
        message = f"No endpoint matches {request.method} {request.url.path}"
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": phrase, "details": {"message": message}},
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    # Logged in full, reported generically: the exception would leak internals.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "error": HTTPStatus.INTERNAL_SERVER_ERROR.phrase,
            "details": {"message": "An unexpected error occurred"},
        },
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
