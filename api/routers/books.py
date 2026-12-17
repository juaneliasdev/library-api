"""HTTP routes for books."""

import logging
from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from api.database import get_db
from api.models import BookDB
from api.repositories import SQLAlchemyBookRepository
from api.schemas import BookCreate, BookResponse
from api.services import BookManager

NOT_FOUND_RESPONSE: dict[int | str, dict[str, Any]] = {status.HTTP_404_NOT_FOUND: {"description": "Book not found."}}

router = APIRouter(prefix="/books", tags=["books"])

logger = logging.getLogger(__name__)


def log_book_event(action: str, book_id: int) -> None:
    """
    Write an audit entry for an access to a book or a change to it.

    Args:
        `action` (`str`): What happened to the book, e.g. `"read"` or `"created"`.
        `book_id` (`int`): The ID of the affected book.
    """
    # `%s` arguments instead of f-strings: the Python logging docs format them only if the entry is written.
    logger.info("Book %s %s.", book_id, action)


def get_book_mgr(db: Annotated[Session, Depends(get_db)]) -> BookManager:
    """Build a `BookManager` working on the request's database session."""
    return BookManager(SQLAlchemyBookRepository(db))


# `Annotated` alias for the dependency: FastAPI's recommended way to declare `Depends`.
BookManagerDep = Annotated[BookManager, Depends(get_book_mgr)]


@router.get("", response_model=list[BookResponse])
def list_books(bg_tasks: BackgroundTasks, mgr: BookManagerDep) -> list[BookDB]:
    """List every book."""
    books = mgr.list_all()
    bg_tasks.add_task(logger.info, "Listed %s books.", len(books))

    return books


@router.get("/{book_id}", response_model=BookResponse, responses=NOT_FOUND_RESPONSE)
def get_book(book_id: int, bg_tasks: BackgroundTasks, mgr: BookManagerDep) -> BookDB:
    """Get a book by its `id`."""
    book = mgr.get(book_id)
    bg_tasks.add_task(log_book_event, "read", book_id)

    return book


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(data: BookCreate, bg_tasks: BackgroundTasks, mgr: BookManagerDep) -> BookDB:
    """Create a book."""
    created = mgr.create(data)
    bg_tasks.add_task(log_book_event, "created", created.id)

    return created


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND_RESPONSE)
def delete_book(book_id: int, bg_tasks: BackgroundTasks, mgr: BookManagerDep) -> None:
    """Delete a book."""
    mgr.delete(book_id)
    bg_tasks.add_task(log_book_event, "deleted", book_id)