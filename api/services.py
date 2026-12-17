"""Business logic: `BookManager`, which applies the book rules on top of a `BookRepository`."""

from api.exceptions import BookNotFoundError
from api.models import BookDB
from api.repositories import BookRepository
from api.schemas import BookCreate


class BookManager:
    """Applies the business rules for books on top of any `BookRepository`."""

    _repository: BookRepository

    def __init__(self, repository: BookRepository) -> None:
        """
        Class constructor.

        Args:
            `repository` (`BookRepository`): Where books are stored.
        """
        self._repository = repository

    def create(self, data: BookCreate) -> BookDB:
        """
        Store a new book built from the validated request body.

        Args:
            `data` (`BookCreate`): The validated request body.

        Returns:
            `BookDB`: The stored book, with its generated fields filled in.
        """
        return self._repository.add(BookDB(**data.model_dump()))

    def delete(self, book_id: int) -> None:
        """
        Remove a book.

        Args:
            `book_id` (`int`): The ID of the book.

        Raises:
            `BookNotFoundError`: If no book has the given ID.
        """
        self._repository.delete(self.get(book_id))

    def get(self, book_id: int) -> BookDB:
        """
        Return the book with the given ID.

        Args:
            `book_id` (`int`): The ID of the book.

        Returns:
            `BookDB`: The matching book.

        Raises:
            `BookNotFoundError`: If no book has the given ID.
        """
        book = self._repository.get(book_id)

        if book is None:
            raise BookNotFoundError(book_id)

        return book

    def list_all(self) -> list[BookDB]:
        """
        Return every book.

        Returns:
            `list[BookDB]`: All the books; an empty list if there are none.
        """
        return self._repository.list_all()