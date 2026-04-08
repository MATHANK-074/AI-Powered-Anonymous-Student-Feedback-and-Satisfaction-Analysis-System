"""Database configuration for the FastAPI app."""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# SQLite database URL (stored as a local file during development)
DATABASE_URL = "sqlite:///./confessions.db"

# Required for SQLite when using FastAPI with threads
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Session factory used in request lifecycle
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()
