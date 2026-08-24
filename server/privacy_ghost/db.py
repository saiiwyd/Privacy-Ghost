"""SQLAlchemy engine + session management. Trivial for SQLite, adapts to Postgres."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .models import Base
from .settings import Settings


def create_engine_for(settings: Settings) -> Engine:
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        # FastAPI runs each request on its own thread.
        connect_args["check_same_thread"] = False
    return create_engine(settings.database_url, connect_args=connect_args, future=True)


def init_schema(engine: Engine) -> None:
    """Create tables if they don't exist. Trivial migrations for v0.1.

    Once we have multiple users in production, migrations move to Alembic.
    """
    Base.metadata.create_all(engine)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False, future=True)


def yield_session(factory: sessionmaker[Session]) -> Iterator[Session]:
    """FastAPI dependency. Use ``Depends(yield_session)``."""
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
