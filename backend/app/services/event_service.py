from datetime import datetime, timezone

from sqlalchemy import select, func, update
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate
from app.models.reservation import Reservation


class InvalidEvent(Exception):
    pass


def create_event(
    db: Session,
    data: EventCreate,
    organizer_id: int
) -> Event:

    if data.start_time <= datetime.now(timezone.utc):
        raise InvalidEvent("Event must start in the future")

    event = Event(
        **data.model_dump(),
        organizer_id=organizer_id
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


def list_events(
    db: Session,
    search: str | None = None,
    category: str | None = None,
    limit: int = 20,
    offset: int = 0
) -> list[Event]:

    statement = select(Event).where(
        Event.status == "published",
        Event.start_time > func.now()
    )

    if search:
        statement = statement.where(
            Event.title.icontains(search, autoescape=True)
        )

    if category:
        statement = statement.where(
            func.lower(Event.category) == category.lower()
        )

    statement = (
        statement
        .order_by(Event.start_time, Event.event_id)
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_event(
    db: Session,
    event_id: int
) -> Event | None:

    statement = select(Event).where(
        Event.event_id == event_id,
        Event.status == "published"
    )

    return db.scalar(statement)

class EventNotFound(Exception):
    pass


class EventConflict(Exception):
    pass


def lock_owned_event(
    db: Session,
    event_id: int,
    organizer_id: int
) -> Event:

    statement = select(Event).where(
        Event.event_id == event_id,
        Event.organizer_id == organizer_id
    ).with_for_update()

    event = db.scalar(statement)

    if event is None:
        raise EventNotFound()

    return event


def update_event(
    db: Session,
    event_id: int,
    organizer_id: int,
    data: EventUpdate
) -> Event:

    event = lock_owned_event(db, event_id, organizer_id)

    if event.status == "cancelled":
        raise EventConflict("Cancelled events cannot be updated")

    if event.start_time <= datetime.now(timezone.utc):
        raise EventConflict("Event has already started")

    changes = data.model_dump(exclude_unset=True)

    new_capacity = changes.get("capacity", event.capacity)
    new_start = changes.get("start_time", event.start_time)
    new_end = changes.get("end_time", event.end_time)
    new_status = changes.get("status", event.status)

    if new_capacity < event.reserved_count:
        raise EventConflict("Capacity cannot be below reserved seats")

    if new_end <= new_start:
        raise InvalidEvent("End time must be after start time")

    if new_start <= datetime.now(timezone.utc):
        raise InvalidEvent("Event must start in the future")

    if new_status == "draft" and event.reserved_count > 0:
        raise EventConflict("Events with reservations cannot become drafts")

    for field, value in changes.items():
        setattr(event, field, value)

    event.version += 1

    db.commit()
    db.refresh(event)

    return event


def cancel_event(
    db: Session,
    event_id: int,
    organizer_id: int
) -> Event:

    event = lock_owned_event(db, event_id, organizer_id)

    if event.status == "cancelled":
        db.commit()
        return event

    if event.start_time <= datetime.now(timezone.utc):
        raise EventConflict("Event has already started")

    statement = (
        update(Reservation)
        .where(
            Reservation.event_id == event_id,
            Reservation.status.in_(["held", "confirmed"])
        )
        .values(
            status="cancelled",
            cancelled_at=func.now(),
            updated_at=func.now()
        )
    )

    db.execute(statement)

    event.status = "cancelled"
    event.reserved_count = 0
    event.version += 1

    db.commit()
    db.refresh(event)

    return event

def list_organizer_events(
    db: Session,
    organizer_id: int,
    limit: int = 20,
    offset: int = 0
) -> list[Event]:

    statement = (
        select(Event)
        .where(Event.organizer_id == organizer_id)
        .order_by(Event.start_time, Event.event_id)
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def list_event_attendees(
    db: Session,
    event_id: int,
    organizer_id: int,
    limit: int = 20,
    offset: int = 0
) -> list[dict]:

    event = db.scalar(
        select(Event).where(
            Event.event_id == event_id,
            Event.organizer_id == organizer_id
        )
    )

    if event is None:
        raise EventNotFound()

    statement = (
        select(
            Reservation.reservation_id,
            User.user_id,
            User.full_name,
            Reservation.confirmed_at
        )
        .join(User, Reservation.user_id == User.user_id)
        .where(
            Reservation.event_id == event_id,
            Reservation.status == "confirmed"
        )
        .order_by(Reservation.reservation_id)
        .offset(offset)
        .limit(limit)
    )

    result = db.execute(statement).mappings().all()

    return [dict(row) for row in result]