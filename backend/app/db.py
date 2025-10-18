"""Database session and engine configuration."""

from collections.abc import Generator
from contextlib import contextmanager
from typing import Optional

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "sqlite:///./cheapy.db"
_engine: Optional[create_engine] = None


def get_engine():
    """Create (or reuse) the SQLModel engine."""
    global _engine
    if _engine is None:
        _engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
    return _engine


def init_db() -> None:
    """Create all database tables."""
    SQLModel.metadata.create_all(get_engine())


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    """Provide a transactional scope around a series of operations."""
    session = Session(get_engine())
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a session."""
    with session_scope() as session:
        yield session
