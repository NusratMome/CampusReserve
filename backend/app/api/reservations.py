from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.reservation import (
    ReservationCreate,
    ReservationResponse
)

from app.services.reservation_service import (
    create_reservation,
    cancel_reservation,
    list_my_reservations,
    get_my_reservation,
    ReservationConflict,
    ReservationEventNotFound,
    ReservationNotFound
)


router = APIRouter(
    prefix="/api/v1/reservations",
    tags=["Reservations"]
)


@router.post(
    "",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED
)
def reserve_seat(
    data: ReservationCreate,
    current_user: User = Depends(require_roles("student")),
    db: Session = Depends(get_db)
):
    try:
        return create_reservation(
            db,
            current_user.user_id,
            data.event_id
        )

    except ReservationEventNotFound as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except ReservationConflict as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )


@router.get(
    "/me",
    response_model=list[ReservationResponse]
)
def my_reservations(
    current_user: User = Depends(require_roles("student")),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return list_my_reservations(
        db,
        current_user.user_id,
        limit,
        offset
    )


@router.get(
    "/{reservation_id}",
    response_model=ReservationResponse
)
def read_reservation(
    reservation_id: int = Path(ge=1, le=2**63 - 1),
    current_user: User = Depends(require_roles("student")),
    db: Session = Depends(get_db)
):
    try:
        return get_my_reservation(
            db,
            current_user.user_id,
            reservation_id
        )

    except ReservationNotFound as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )


@router.post(
    "/{reservation_id}/cancel",
    response_model=ReservationResponse
)
def cancel(
    reservation_id: int = Path(ge=1, le=2**63 - 1),
    current_user: User = Depends(require_roles("student")),
    db: Session = Depends(get_db)
):
    try:
        return cancel_reservation(
            db,
            current_user.user_id,
            reservation_id
        )

    except ReservationNotFound as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except ReservationConflict as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )