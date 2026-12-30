from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.reservation import Reservation


class ReservationConflict(Exception):
    pass


class ReservationEventNotFound(Exception):
    pass


class ReservationNotFound(Exception):
    pass


def create_reservation(
    db: Session,
    user_id: int,
    event_id: int
) -> Reservation:

    try:
        statement = (
            select(Event)
            .where(Event.event_id == event_id)
            .with_for_update()
        )

        event = db.scalar(statement)

        if event is None or event.status != "published":
            raise ReservationEventNotFound(
                "Event not found or unavailable"
            )

        now = datetime.now(timezone.utc)

        if event.start_time <= now:
            raise ReservationConflict("Event has already started")

        existing_reservation = db.scalar(
            select(Reservation.reservation_id).where(
                Reservation.user_id == user_id,
                Reservation.event_id == event_id,
                Reservation.status.in_(["held", "confirmed"])
            )
        )

        if existing_reservation is not None:
            raise ReservationConflict(
                "You already have an active reservation"
            )

        if event.reserved_count >= event.capacity:
            raise ReservationConflict("No seats available")

        reservation = Reservation(
            user_id=user_id,
            event_id=event_id,
            status="confirmed",
            confirmed_at=now
        )

        event.reserved_count += 1
        event.version += 1

        db.add(reservation)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None
            ) == "uq_reservations_active_user_event"
        ):
            raise ReservationConflict(
                "You already have an active reservation"
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise

    db.refresh(reservation)

    return reservation

def cancel_reservation(
    db: Session,
    user_id: int,
    reservation_id: int
) -> Reservation:

    try:
        event_id = db.scalar(
            select(Reservation.event_id).where(
                Reservation.reservation_id == reservation_id,
                Reservation.user_id == user_id
            )
        )

        if event_id is None:
            raise ReservationNotFound("Reservation not found")

        event = db.scalar(
            select(Event)
            .where(Event.event_id == event_id)
            .with_for_update()
        )

        if event is None:
            raise ReservationNotFound("Event not found")

        reservation = db.scalar(
            select(Reservation)
            .where(
                Reservation.reservation_id == reservation_id,
                Reservation.user_id == user_id
            )
            .with_for_update()
        )

        if reservation is None:
            raise ReservationNotFound("Reservation not found")

        if reservation.status == "cancelled":
            db.commit()
            return reservation

        if reservation.status not in ("held", "confirmed"):
            raise ReservationConflict(
                "Reservation is no longer active"
            )

        now = datetime.now(timezone.utc)

        if event.start_time <= now:
            raise ReservationConflict(
                "Event has already started"
            )

        if event.reserved_count <= 0:
            raise RuntimeError("Inconsistent reserved seat count")

        reservation.status = "cancelled"
        reservation.cancelled_at = now

        event.reserved_count -= 1
        event.version += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(reservation)

    return reservation

def list_my_reservations(
    db: Session,
    user_id: int,
    limit: int = 20,
    offset: int = 0
) -> list[Reservation]:

    statement = (
        select(Reservation)
        .where(Reservation.user_id == user_id)
        .order_by(Reservation.reservation_id.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_my_reservation(
    db: Session,
    user_id: int,
    reservation_id: int
) -> Reservation:

    statement = select(Reservation).where(
        Reservation.reservation_id == reservation_id,
        Reservation.user_id == user_id
    )

    reservation = db.scalar(statement)

    if reservation is None:
        raise ReservationNotFound("Reservation not found")

    return reservation