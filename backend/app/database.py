"""
Database configuration module.

Sets up the SQLite engine, SQLAlchemy session factory, declarative Base,
and dependency helper `get_db` for FastAPI routes.
"""

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./couple_finance.db")

# SQLite requires check_same_thread=False when used across FastAPI threads
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy database session and close it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all database tables defined on Base.metadata."""
    # Import models so SQLAlchemy registers all tables before create_all
    from backend.app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
