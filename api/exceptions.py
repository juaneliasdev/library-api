"""Domain exceptions, independent of HTTP; `main.py` maps them to status codes."""


class BookError(Exception):
    """Base class for every domain error raised by `BookManager`."""


class BookNotFoundError(BookError):
    """Raised when no book has the requested ID."""

    book_id: int

    def __init__(self, book_id: int) -> None:
        super().__init__(f"Book {book_id} not found.")
        self.book_id = book_id