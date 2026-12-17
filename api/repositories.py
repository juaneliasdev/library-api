"""Data-access layer: an abstract `BookDB` repository and its SQLAlchemy implementation."""

from abc import ABC, abstractmethod

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models import BookDB


class BookRepository(ABC):
    """Contract for storing and retrieving `BookDB` instances, independent of the storage technology."""

    @abstractmethod
    def add(self, book: BookDB) -> BookDB:
        """
        Store a new book and return it with its generated fields (`id`, defaults) filled in.

        Args:
            `book` (`BookDB`): The object to insert into the database.

        Returns:
            `BookDB`: The inserted record.
        """

    @abstractmethod
    def delete(self, book: BookDB) -> None:
        """
        Remove a book.

        Args:
            `book` (`BookDB`): A record previously obtained from this repository.
        """

    @abstractmethod
    def get(self, book_id: int) -> BookDB | None:
        """
        Return the book with the given ID.

        Args:
            `book_id` (`int`): The ID of the book to retrieve.

        Returns:
            `BookDB | None`: The matching record, or `None` if it doesn't exist.
        """

    @abstractmethod
    def list_all(self) -> list[BookDB]:
        """
        Return every book, ordered by `id`.

        Returns:
            `list[BookDB]`: All the stored records; an empty list if there are none.
        """


class SQLAlchemyBookRepository(BookRepository):
    """`BookRepository` backed by a SQLAlchemy session."""

    _session: Session

    def __init__(self, session: Session) -> None:
        """
        Class constructor.

        Args:
            `session` (`Session`): The SQLAlchemy session used for every operation.
        """
        self._session = session

    def add(self, book: BookDB) -> BookDB:
        self._session.add(book)
        self._session.commit()
        self._session.refresh(book)

        return book

    def delete(self, book: BookDB) -> None:
        self._session.delete(book)
        self._session.commit()

    def get(self, book_id: int) -> BookDB | None:
        return self._session.get(BookDB, book_id)

    def list_all(self) -> list[BookDB]:
        return list(self._session.scalars(select(BookDB).order_by(BookDB.id)))