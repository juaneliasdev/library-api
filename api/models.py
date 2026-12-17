"""SQLAlchemy ORM models: how books are stored in the database."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.database import Base

# MariaDB's `VARCHAR` requires a length; `Mapped[str]` alone gives `String` without one. Keep in step with `schemas.py`.
TEXT_FIELD_MAX_LENGTH = 255


class BookDB(Base):
    """Row of the `book` table."""

    __tablename__ = "book"

    id: Mapped[int] = mapped_column(primary_key=True)  # A single `Integer` primary key autoincrements by default (`autoincrement="auto"`): the database assigns it on insert.
    title: Mapped[str] = mapped_column(String(TEXT_FIELD_MAX_LENGTH))
    description: Mapped[str | None] = mapped_column(Text)  # `Mapped[X | None]` makes the column nullable; `Mapped[X]` makes it `NOT NULL`.
    author: Mapped[str] = mapped_column(String(TEXT_FIELD_MAX_LENGTH))
    published_year: Mapped[int | None] = mapped_column()  # In SQLAlchemy 2.0, `mapped_column()` works out the column type from the `Mapped[...]` annotation. `Mapped[int]` → `Integer`.
    available_units: Mapped[int] = mapped_column()