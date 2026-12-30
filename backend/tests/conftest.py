from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from app.models.user import User
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from app.db.session import engine, SessionLocal


def reset_test_database():
    with engine.begin() as connection:

        database, user = connection.execute(
            text("SELECT current_database(), current_user")
        ).one()

        if (
            database != "campusreserve_test"
            or user != "campusreserve_test_user"
        ):
            raise RuntimeError(
                "Tests must use the dedicated test database!"
            )

        connection.execute(text("""
            TRUNCATE TABLE
                public.idempotency_keys,
                public.reservations,
                public.events,
                public.users
            RESTART IDENTITY
        """))


@pytest.fixture
def clean_db():
    reset_test_database()

    yield

    reset_test_database()


@pytest.fixture
def client(clean_db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db_session(clean_db):
    with SessionLocal() as session:
        yield session

@pytest.fixture
def make_user(client, db_session):

    def create_user(email, role="student"):
        password = "TestPassword123"

        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Test User",
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 201

        if role != "student":
            user = db_session.scalar(
                select(User).where(User.email == email)
            )

            user.role = role
            db_session.commit()

        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 200

        token = response.json()["access_token"]

        return {"Authorization": f"Bearer {token}"}

    return create_user


@pytest.fixture
def event_payload():
    start = datetime.now(timezone.utc) + timedelta(days=7)
    end = start + timedelta(hours=2)

    return {
        "title": "Python Coding Workshop",
        "description": "Learn Python programming at Rutgers.",
        "category": "Technology",
        "location": "Rutgers Newark",
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
        "capacity": 50,
        "status": "published"
    }