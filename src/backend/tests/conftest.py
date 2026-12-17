import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.deps import get_current_user
from app.database import Base, get_db
from app.main import app
from app.models.user import User


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def api_client(database):
    user = User(
        email="hr@example.com",
        hashed_password="not-used",
        full_name="HR Manager",
    )
    database.add(user)
    database.commit()
    database.refresh(user)

    def override_get_db():
        yield database

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: user
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client(database):
    def override_get_db():
        yield database

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides.pop(get_current_user, None)
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def raw_csv_bytes():
    return (
        b"ID,Reason for Absence,Date,Transportation Expense,Distance to Work,"
        b"Age,Daily Work Load Average,Body Mass Index,Education,Children,Pets,"
        b"Absenteeism Time in Hours\n"
        b"1,1,01/01/2024,100,10,35,250,24,2,0,1,8\n"
        b"2,26,02/01/2024,150,20,45,300,27,,1,0,2\n"
    )
