from sqlalchemy import select

from app.models.user import User


TEST_USER = {
    "full_name": "Test Student",
    "email": "student@example.com",
    "password": "StudentTest123"
}


def register_student(client):
    return client.post(
        "/api/v1/auth/register",
        json=TEST_USER
    )


def login_student(client):
    return client.post(
        "/api/v1/auth/login",
        json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        }
    )


def get_auth_headers(client):
    response = login_student(client)

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

def test_register_student(client, db_session):
    response = register_student(client)

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == TEST_USER["email"]
    assert data["role"] == "student"
    assert "password_hash" not in data

    user = db_session.scalar(
        select(User).where(
            User.email == TEST_USER["email"]
        )
    )

    assert user is not None
    assert user.password_hash != TEST_USER["password"]


def test_duplicate_email(client):
    assert register_student(client).status_code == 201

    response = register_student(client)

    assert response.status_code == 409


def test_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={**TEST_USER, "email": "invalid-email"}
    )

    assert response.status_code == 422


def test_role_escalation(client):
    response = client.post(
        "/api/v1/auth/register",
        json={**TEST_USER, "role": "admin"}
    )

    assert response.status_code == 422

def test_successful_login(client):
    assert register_student(client).status_code == 201

    response = login_student(client)

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_wrong_password(client):
    assert register_student(client).status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": TEST_USER["email"],
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_nonexistent_user(client):
    response = login_student(client)

    assert response.status_code == 401

def test_authenticated_user(client):
    assert register_student(client).status_code == 201

    headers = get_auth_headers(client)

    response = client.get(
        "/api/v1/users/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["email"] == TEST_USER["email"]


def test_missing_token(client):
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401

def test_student_cannot_access_admin(client):
    assert register_student(client).status_code == 201

    headers = get_auth_headers(client)

    response = client.get(
        "/api/v1/admin/users",
        headers=headers
    )

    assert response.status_code == 403


def test_admin_can_access_admin(client, db_session):
    assert register_student(client).status_code == 201

    user = db_session.scalar(
        select(User).where(
            User.email == TEST_USER["email"]
        )
    )

    user.role = "admin"
    db_session.commit()

    headers = get_auth_headers(client)

    response = client.get(
        "/api/v1/admin/users",
        headers=headers
    )

    assert response.status_code == 200


def test_disabled_user_cannot_use_token(client, db_session):
    assert register_student(client).status_code == 201

    headers = get_auth_headers(client)

    user = db_session.scalar(
        select(User).where(
            User.email == TEST_USER["email"]
        )
    )

    user.is_active = False
    db_session.commit()

    response = client.get(
        "/api/v1/users/me",
        headers=headers
    )

    assert response.status_code == 401