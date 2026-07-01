"""
Database engine and session management.

Provides centralized database connection handling using SQLAlchemy,
with a context-managed session factory for safe transaction control.
"""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from config import Config

# ─── Engine Setup ───────────────────────────────────────────────────────
# Ensure the database directory exists before creating the engine
Config.init_directories()

engine = create_engine(
    Config.DATABASE_URI,
    echo=False,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False}  # SQLite-specific
)

# Enable WAL mode and foreign keys for SQLite performance


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record) -> None:
    """Configure SQLite for better concurrency and data integrity."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# ─── Session Factory ─────────────────────────────────────────────────────────
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """
    Provide a transactional database session.

    Usage:
        with get_session() as session:
            products = session.query(Product).all()

    Automatically commits on success, rolls back on error.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Create all database tables from the ORM models."""
    from database.models import Base
    Base.metadata.create_all(bind=engine)
