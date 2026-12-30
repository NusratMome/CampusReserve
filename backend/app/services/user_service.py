from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate


class EmailAlreadyRegistered(Exception):
    pass


def register_user(db: Session, data: UserCreate) -> User:
    user = User(
        full_name=data.full_name,
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        role="student"
    )

    try:
        db.add(user)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and exc.orig.diag.constraint_name == "users_email_key"
        ):
            raise EmailAlreadyRegistered() from exc

        raise

    db.refresh(user)

    return user


DUMMY_PASSWORD_HASH = hash_password("dummy-password-for-validation")


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    statement = select(User).where(
        User.email == email.lower()
    )

    user = db.scalar(statement)

    if user is None:
        verify_password(password, DUMMY_PASSWORD_HASH)
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user