from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventUpdate,
    AttendeeResponse
)

from app.services.event_service import (
    create_event,
    list_events,
    get_event,
    update_event,
    cancel_event,
    InvalidEvent,
    EventNotFound,
    EventConflict,
    list_organizer_events,
    list_event_attendees,
)


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"]
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create(
    data: EventCreate,
    current_user: User = Depends(require_roles("organizer")),
    db: Session = Depends(get_db)
):
    try:
        return create_event(
            db,
            data,
            current_user.user_id
        )

    except InvalidEvent as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        )

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None
            ) == "uq_events_active_organizer_title_start"
        ):
            raise HTTPException(
                status_code=409,
                detail="An event with this title and start time already exists"
            ) from exc

        raise


@router.get(
    "",
    response_model=list[EventResponse]
)
def search_events(
    search: str | None = Query(default=None, max_length=200),
    category: str | None = Query(default=None, max_length=50),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return list_events(
        db,
        search,
        category,
        limit,
        offset
    )


@router.get(
    "/mine",
    response_model=list[EventResponse]
)
def my_events(
    current_user: User = Depends(require_roles("organizer")),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return list_organizer_events(
        db,
        current_user.user_id,
        limit,
        offset
    )


@router.get(
    "/{event_id}",
    response_model=EventResponse
)
def read_event(
    event_id: int = Path(ge=1, le=2**63 - 1),
    db: Session = Depends(get_db)
):
    event = get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return event


@router.patch(
    "/{event_id}",
    response_model=EventResponse
)
def modify_event(
    data: EventUpdate,
    event_id: int = Path(ge=1, le=2**63 - 1),
    current_user: User = Depends(require_roles("organizer")),
    db: Session = Depends(get_db)
):
    try:
        return update_event(
            db,
            event_id,
            current_user.user_id,
            data
        )

    except EventNotFound:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    except EventConflict as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    except InvalidEvent as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None
            ) == "uq_events_active_organizer_title_start"
        ):
            raise HTTPException(
                status_code=409,
                detail="An event with this title and start time already exists"
            ) from exc

        raise


@router.post(
    "/{event_id}/cancel",
    response_model=EventResponse
)
def remove_event(
    event_id: int = Path(ge=1, le=2**63 - 1),
    current_user: User = Depends(require_roles("organizer")),
    db: Session = Depends(get_db)
):
    try:
        return cancel_event(
            db,
            event_id,
            current_user.user_id
        )

    except EventNotFound:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    except EventConflict as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )


@router.get(
    "/{event_id}/reservations",
    response_model=list[AttendeeResponse]
)
def event_attendees(
    event_id: int = Path(ge=1, le=2**63 - 1),
    current_user: User = Depends(require_roles("organizer")),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    try:
        return list_event_attendees(
            db,
            event_id,
            current_user.user_id,
            limit,
            offset
        )

    except EventNotFound:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )