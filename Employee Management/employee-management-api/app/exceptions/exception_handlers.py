import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.custom_exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundException)
    async def handle_not_found(_: Request, exc: NotFoundException) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(ConflictException)
    async def handle_conflict(_: Request, exc: ConflictException) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @app.exception_handler(UnauthorizedException)
    async def handle_unauthorized(_: Request, exc: UnauthorizedException) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message})

    @app.exception_handler(ForbiddenException)
    async def handle_forbidden(_: Request, exc: ForbiddenException) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": exc.message})

    @app.exception_handler(ValidationException)
    async def handle_validation(_: Request, exc: ValidationException) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": exc.message})

    @app.exception_handler(RuntimeError)
    async def handle_runtime_error(_: Request, exc: RuntimeError) -> JSONResponse:
        """Handle database and critical runtime errors"""
        error_msg = str(exc)
        logger.error(f"RuntimeError: {error_msg}")
        
        # Return meaningful error response
        if "MongoDB" in error_msg or "database" in error_msg.lower():
            return JSONResponse(
                status_code=503,
                content={"detail": "Service temporarily unavailable. Database connection error."}
            )
        
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error. Please try again later."}
        )

    @app.exception_handler(Exception)
    async def handle_general_exception(_: Request, exc: Exception) -> JSONResponse:
        """Catch all unhandled exceptions"""
        error_msg = str(exc)
        logger.error(f"Unhandled exception: {type(exc).__name__}: {error_msg}")
        
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error. Please contact support."}
        )
