"""
Database connection and engine setup.

Uses SQLAlchemy Core (not ORM) with a connection pool.
The engine is a module-level singleton. All repository modules import from here.
"""
from __future__ import annotations

import logging

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import QueuePool

from config.settings import settings

logger = logging.getLogger(__name__)

_engine: Engine | None = None


def get_engine() -> Engine:
    """Return the module-level engine, creating it on first call."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url,
            poolclass=QueuePool,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,       # verify connections before use
            pool_recycle=3600,        # recycle connections after 1 hour
            echo=settings.debug,      # log SQL when debug=True
        )
        logger.info("Database engine created")
    return _engine


def check_connection() -> bool:
    """
    Verify the database is reachable.
    Returns True on success, False on failure. Never raises.
    Used by the health check endpoint.
    """
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        logger.exception("Database health check failed")
        return False
