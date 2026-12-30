from sqlalchemy import text


def test_database_isolation(db_session):
    database = db_session.scalar(
        text("SELECT current_database()")
    )

    assert database == "campusreserve_test"


def test_empty_database(db_session):
    user_count = db_session.scalar(
        text("SELECT COUNT(*) FROM users")
    )

    assert user_count == 0


def test_api_client(client):
    response = client.get("/health/live")

    assert response.status_code == 200