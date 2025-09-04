"""
Módulo de configuración de base de datos y sesión SQLAlchemy.
Incluye:
- URL por variables de entorno
- Pooling para alta concurrencia
- get_db() como dependencia de FastAPI
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Variables de entorno:
# - DATABASE_URL (prod/dev): postgresql+psycopg2://user:pass@host:port/db
# - DATABASE_URL_TEST (tests)
DEFAULT_URL_LOCAL = "postgresql+psycopg2://todo_user:todo_password@localhost:5432/todo_db"
DEFAULT_URL_DOCKER = "postgresql+psycopg2://postgres:postgres@db:5432/todo_db"

DATABASE_URL = os.getenv("DATABASE_URL") or (
    DEFAULT_URL_DOCKER if os.getenv("RUNNING_IN_DOCKER") == "1" else DEFAULT_URL_LOCAL
)
DATABASE_URL_TEST = os.getenv("DATABASE_URL_TEST")

# Motor con pooling para concurrencia y pre_ping para conexiones muertas
engine = create_engine(
    DATABASE_URL,
    pool_size=int(os.getenv("DB_POOL_SIZE", "20")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "20")),
    pool_pre_ping=True,
    pool_recycle=1800,  # reciclar conexiones largas
    echo=os.getenv("SQL_ECHO", "0") == "1",
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base declarativa para modelos."""


@contextmanager
def session_scope():
    """
    Context manager útil en scripts o tareas batch.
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


def get_db() -> Generator:
    """
    Dependencia para FastAPI: abre/cierra una sesión por request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()