from app.models.event import Event


def create_event(client, headers, payload):
    response = client.post(
        "/api/v1/events",
        json=payload,
        headers=headers
    )

    assert response.status_code == 201, response.text

    return response.json()

def test_organizer_creates_event(
    client, make_user, event_payload, db_session
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    data = create_event(client, headers, event_payload)

    assert data["title"] == event_payload["title"]
    assert data["capacity"] == 50
    assert data["reserved_count"] == 0
    assert data["available_seats"] == 50

    event = db_session.get(Event, data["event_id"])

    assert event is not None
    assert event.capacity == 50


def test_student_cannot_create_event(
    client, make_user, event_payload
):
    headers = make_user("student@example.com")

    response = client.post(
        "/api/v1/events",
        json=event_payload,
        headers=headers
    )

    assert response.status_code == 403

def test_invalid_event_capacity(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    response = client.post(
        "/api/v1/events",
        json={**event_payload, "capacity": 0},
        headers=headers
    )

    assert response.status_code == 422


def test_invalid_event_time(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    response = client.post(
        "/api/v1/events",
        json={
            **event_payload,
            "end_time": event_payload["start_time"]
        },
        headers=headers
    )

    assert response.status_code == 422

def test_duplicate_event(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    create_event(client, headers, event_payload)

    response = client.post(
        "/api/v1/events",
        json=event_payload,
        headers=headers
    )

    assert response.status_code == 409

def test_public_can_view_published_event(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    event = create_event(client, headers, event_payload)

    response = client.get(
        f"/api/v1/events/{event['event_id']}"
    )

    assert response.status_code == 200
    assert response.json()["title"] == event_payload["title"]


def test_public_cannot_view_draft_event(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    event = create_event(
        client,
        headers,
        {**event_payload, "status": "draft"}
    )

    response = client.get(
        f"/api/v1/events/{event['event_id']}"
    )

    assert response.status_code == 404

def test_organizer_updates_event(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    event = create_event(client, headers, event_payload)

    response = client.patch(
        f"/api/v1/events/{event['event_id']}",
        json={"capacity": 100},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["capacity"] == 100


def test_other_organizer_cannot_update_event(
    client, make_user, event_payload
):
    owner_headers = make_user(
        "owner@example.com", "organizer"
    )

    other_headers = make_user(
        "other@example.com", "organizer"
    )

    event = create_event(
        client, owner_headers, event_payload
    )

    response = client.patch(
        f"/api/v1/events/{event['event_id']}",
        json={"capacity": 100},
        headers=other_headers
    )

    assert response.status_code in (403, 404)

    response = client.get(
        f"/api/v1/events/{event['event_id']}"
    )

    assert response.status_code == 200
    assert response.json()["capacity"] == 50

def test_organizer_cancels_event(
    client, make_user, event_payload, db_session
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    event = create_event(client, headers, event_payload)

    event_id = event["event_id"]

    response = client.post(
        f"/api/v1/events/{event_id}/cancel",
        headers=headers
    )

    assert response.status_code == 200

    stored_event = db_session.get(Event, event_id)

    assert stored_event.status == "cancelled"

    response = client.get(
        f"/api/v1/events/{event_id}"
    )

    assert response.status_code == 404

def test_update_creates_duplicate_event(
    client, make_user, event_payload
):
    headers = make_user(
        "organizer@example.com", "organizer"
    )

    create_event(client, headers, event_payload)

    second = create_event(
        client,
        headers,
        {**event_payload, "title": "Second Workshop"}
    )

    response = client.patch(
        f"/api/v1/events/{second['event_id']}",
        json={"title": event_payload["title"]},
        headers=headers
    )

    assert response.status_code == 409