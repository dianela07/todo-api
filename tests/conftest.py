"""
Fixtures de pytest:
- Base de datos de pruebas (PostgreSQL) aislada
- Cliente de Test (FastAPI)
- Usuario y token útiles para pruebas
NOTA: Asegúrate de tener una BD de pruebas corriendo:
  export DATABASE_URL_TEST="postgresql+psycopg2://postgres:postgres@localhost:5432/todo_test"
"""
from __future__ import annotations

import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ..app.main import app
from ..app.database import Base, get_db
from ..app.auth import create_access_token, get_password_hash
from ..app.models import User

TEST_DB_URL = os.getenv(
    "DATABASE_URL_TEST", "postgresql+psycopg2://postgres:postgres@localhost:5432/todo_test"
)

# Crear motor y sesión específicos para tests
engine_test = create_engine(TEST_DB_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=engine_test, autoflush=False, autocommit=False, expire_on_commit=False)


@pytest.fixture(scope="session", autouse=True)
def create_test_database():
    # Crear las tablas para tests
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)


@pytest.fixture()
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


# Override de dependencia get_db para usar la sesión de pruebas
@app.dependency_overrides[get_db]
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def test_user(db_session):
    user = User(
        id=uuid.uuid4(),
        username="testuser",
        hashed_password=get_password_hash("testpass"),
        email="test@example.com",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def auth_header(test_user):
    token = create_access_token(subject=test_user.username)
    return {"Authorization": f"Bearer {token}"}
