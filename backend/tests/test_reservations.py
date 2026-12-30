import pytest
from sqlalchemy import select, func

from app.models.event import Event
from app.models.reservation import Reservation


@pytest.fixture
def booking_event(client, make_user, event_payload):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    response = client.post(
        "/api/v1/events",
        json={**event_payload, "capacity": 1},
        headers=headers
    )

    assert response.status_code == 201, response.text

    return response.json()["event_id"], headers


def reserve_seat(client, headers, event_id):
    return client.post(
        "/api/v1/reservations",
        json={
            "event_id": event_id,
            "mode": "confirm"
        },
        headers=headers
    )


def assert_seat_count(db_session, event_id, expected):
    db_session.expire_all()

    event = db_session.get(Event, event_id)

    actual = db_session.scalar(
        select(func.count(Reservation.reservation_id))
        .where(
            Reservation.event_id == event_id,
            Reservation.status.in_(["held", "confirmed"])
        )
    )

    assert event.reserved_count == expected
    assert actual == expected
    assert 0 <= event.reserved_count <= event.capacity

def test_successful_reservation(
    client, make_user, booking_event, db_session
):
    event_id, _ = booking_event

    headers = make_user("student@example.com")

    response = reserve_seat(client, headers, event_id)

    assert response.status_code == 201

    data = response.json()

    assert data["status"] == "confirmed"
    assert data["event_id"] == event_id
    assert data["confirmed_at"] is not None

    reservation = db_session.get(
        Reservation, data["reservation_id"]
    )

    assert reservation.status == "confirmed"

    response = client.get(
        "/api/v1/reservations/me",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert_seat_count(db_session, event_id, 1)

def test_duplicate_reservation(
    client, make_user, booking_event, db_session
):
    event_id, organizer_headers = booking_event

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"capacity": 2},
        headers=organizer_headers
    )

    assert response.status_code == 200

    headers = make_user("student@example.com")

    assert reserve_seat(
        client, headers, event_id
    ).status_code == 201

    response = reserve_seat(client, headers, event_id)

    assert response.status_code == 409

    assert_seat_count(db_session, event_id, 1)


def test_full_event(
    client, make_user, booking_event, db_session
):
    event_id, _ = booking_event

    first = make_user("first@example.com")
    second = make_user("second@example.com")

    assert reserve_seat(
        client, first, event_id
    ).status_code == 201

    response = reserve_seat(client, second, event_id)

    assert response.status_code == 409

    assert_seat_count(db_session, event_id, 1)

def test_reservation_ownership(
    client, make_user, booking_event, db_session
):
    event_id, _ = booking_event

    owner = make_user("owner@example.com")
    other = make_user("other@example.com")

    response = reserve_seat(client, owner, event_id)

    assert response.status_code == 201

    reservation_id = response.json()["reservation_id"]

    response = client.get(
        f"/api/v1/reservations/{reservation_id}",
        headers=other
    )

    assert response.status_code == 404

    response = client.post(
        f"/api/v1/reservations/{reservation_id}/cancel",
        headers=other
    )

    assert response.status_code == 404

    assert_seat_count(db_session, event_id, 1)

def test_cancel_reservation(
    client, make_user, booking_event, db_session
):
    event_id, _ = booking_event

    headers = make_user("student@example.com")

    response = reserve_seat(client, headers, event_id)

    assert response.status_code == 201

    reservation_id = response.json()["reservation_id"]

    response = client.post(
        f"/api/v1/reservations/{reservation_id}/cancel",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["cancelled_at"] is not None

    assert_seat_count(db_session, event_id, 0)

    response = client.post(
        f"/api/v1/reservations/{reservation_id}/cancel",
        headers=headers
    )

    assert response.status_code == 200

    assert_seat_count(db_session, event_id, 0)


def test_released_seat_can_be_booked(
    client, make_user, booking_event, db_session
):
    event_id, _ = booking_event

    first = make_user("first@example.com")
    second = make_user("second@example.com")

    response = reserve_seat(client, first, event_id)

    assert response.status_code == 201

    reservation_id = response.json()["reservation_id"]

    response = client.post(
        f"/api/v1/reservations/{reservation_id}/cancel",
        headers=first
    )

    assert response.status_code == 200

    response = reserve_seat(client, second, event_id)

    assert response.status_code == 201

    assert_seat_count(db_session, event_id, 1)

def test_organizer_cannot_reserve(
    client, booking_event, db_session
):
    event_id, organizer_headers = booking_event

    response = reserve_seat(
        client, organizer_headers, event_id
    )

    assert response.status_code == 403

    assert_seat_count(db_session, event_id, 0)


def test_reserve_nonexistent_event(client, make_user):
    headers = make_user("student@example.com")

    response = reserve_seat(
        client, headers, 999999
    )

    assert response.status_code == 404


def test_reserve_cancelled_event(
    client, make_user, booking_event, db_session
):
    event_id, organizer_headers = booking_event

    response = client.post(
        f"/api/v1/events/{event_id}/cancel",
        headers=organizer_headers
    )

    assert response.status_code == 200

    headers = make_user("student@example.com")

    response = reserve_seat(client, headers, event_id)

    assert response.status_code in (404, 409)

    assert_seat_count(db_session, event_id, 0)

def test_event_cancellation_cancels_reservations(
    client, make_user, booking_event, db_session
):
    event_id, organizer_headers = booking_event

    student_headers = make_user("student@example.com")

    response = reserve_seat(
        client, student_headers, event_id
    )

    assert response.status_code == 201

    reservation_id = response.json()["reservation_id"]

    response = client.post(
        f"/api/v1/events/{event_id}/cancel",
        headers=organizer_headers
    )

    assert response.status_code == 200

    reservation = db_session.get(
        Reservation, reservation_id
    )

    assert reservation.status == "cancelled"

    assert_seat_count(db_session, event_id, 0)

