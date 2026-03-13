"""
Database configuration and session management.
Uses SQLAlchemy with SQLite by default; swap DATABASE_URL for PostgreSQL in production.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agent_lens.db")

# SQLite-specific args: check_same_thread=False needed for FastAPI async context
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a database session and ensures cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Initialize all database tables. Called on app startup."""
    # Import models so Base.metadata is populated
    import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
