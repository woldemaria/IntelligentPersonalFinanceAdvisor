
"""
Database package for the Intelligent Personal Finance Advisor.

This package provides database connectivity, session management,
and the SQLAlchemy declarative base.
"""

from app.database.base import Base
from app.database.connection import engine
from app.database.session import SessionLocal, get_db


__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
]
