"""FastAPI application entry point."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from api import models
from api.database import engine
from api.exceptions import BookError, BookNotFoundError
from api.routers import books


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Create missing tables at startup."""
    models.Base.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(books.router)


# Logger
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


# Exception handlers registered per exception class, not per status code. The
# service raises domain exceptions, and only this layer knows their HTTP meaning.
@app.exception_handler(BookError)
async def book_error_handler(request: Request, exc: BookError) -> JSONResponse:
    """
    Turn a `BookError` into a 400 response.

    Args:
        `request` (`Request`): The request that failed.
        `exc` (`BookError`): The raised exception.

    Returns:
        `JSONResponse`: A 400 response.
    """
    logger.warning("%s %s -> 400: %s", request.method, request.url.path, exc)

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)}
    )


@app.exception_handler(BookNotFoundError)
async def book_not_found_handler(request: Request, exc: BookNotFoundError) -> JSONResponse:
    """
    Turn a `BookNotFoundError` into a 404 response.

    Args:
        `request` (`Request`): The request that failed.
        `exc` (`BookNotFoundError`): The raised exception.

    Returns:
        `JSONResponse`: A 404 response whose `detail` names the missing ID.
    """
    logger.warning("%s %s -> 404: %s", request.method, request.url.path, exc)

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)}
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Log a request that failed validation, then answer with FastAPI's default 422 response.

    FastAPI validates the request before any route runs, so a 422 never reaches the routes.
    Reusing FastAPI's default handler keeps the response unchanged: see
    [Reuse FastAPI's exception handlers](https://fastapi.tiangolo.com/tutorial/handling-errors/#reuse-fastapis-exception-handlers).

    Args:
        `request` (`Request`): The request that failed.
        `exc` (`RequestValidationError`): The validation errors.

    Returns:
        `JSONResponse`: FastAPI's default 422 response, listing the errors in `detail`.
    """
    logger.warning("%s %s -> 422: %s", request.method, request.url.path, exc.errors())

    return await request_validation_exception_handler(request, exc)