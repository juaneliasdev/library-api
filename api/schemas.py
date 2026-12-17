"""Pydantic schemas: the shape of data the API receives and returns."""

from pydantic import BaseModel, ConfigDict, Field

from api.models import TEXT_FIELD_MAX_LENGTH


class BookCreate(BaseModel):
    """Body of a request that creates a book. It has no `id`: the database assigns one."""

    # `model_config` holds options that apply to the whole model, not to a single field.
    # `ConfigDict` is Pydantic v2's typed dictionary for those options; it replaces v1's inner
    # `class Config:`. `str_strip_whitespace=True` trims leading and trailing spaces from every
    # `str` field before `min_length`/`max_length` are checked. E.g.: `"  Demo  "` is stored as
    # `"Demo"`, and a blank `"   "` becomes `""` and is rejected by `min_length=1`.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(description="The book's title.", min_length=1, max_length=TEXT_FIELD_MAX_LENGTH)
    description: str | None = Field(default=None, description="What this volume is about.")
    author: str = Field(description="Who wrote this work.", min_length=1, max_length=TEXT_FIELD_MAX_LENGTH)
    published_year: int | None = Field(default=None, description="The year the book was released.")
    available_units: int = Field(default=1, description="How many copies are currently available in the library.", ge=0)


class BookResponse(BookCreate):
    """A book as the API returns it: the request fields plus the `id` the database assigned."""

    # `from_attributes=True` lets `BookResponse.model_validate(book_db)` read the fields from
    # the attributes of a SQLAlchemy `BookDB` object instead of requiring a `dict`. A subclass's
    # `model_config` is merged with its parent's, so `str_strip_whitespace` still applies.
    model_config = ConfigDict(from_attributes=True)

    id: int