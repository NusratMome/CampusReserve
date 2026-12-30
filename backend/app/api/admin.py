from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse


router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Administration"]
)


@router.get(
    "/users",
    response_model=list[UserResponse]
)
def list_users(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    statement = (
        select(User)
        .order_by(User.user_id)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()