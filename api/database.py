"""Database infrastructure: engine, session factory and declarative base."""

from collections.abc import Generator

from sqlalchemy import create_engine, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from api.config import settings

db_url = make_url(settings.db_url)

# Disabled `check_same_thread` is needed for SQLite with FastAPI because one request can use more than one thread.
# Only SQLite's driver knows that argument; MariaDB's (PyMySQL) would reject it.
connect_args = {"check_same_thread": False} if db_url.get_backend_name() == "sqlite" else {}

engine = create_engine(db_url, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)  # Prevent pending changes from flushing, so queries won't see uncommitted objects.


# Preferred approach since SQLAlchemy 2.x (replaces `declarative_base()`).
class Base(DeclarativeBase):
    """Parent class of every ORM model; `Base.metadata` holds their table definitions."""


# FastAPI's recommended pattern: the session is closed even if the endpoint raises.
def get_db() -> Generator[Session]:
    """Yield one database session per call and close it afterwards."""
    with SessionLocal() as db:
        yield db