from datetime import datetime
from sqlalchemy import CheckConstraint
from sqlalchemy import Index, text

from sqlalchemy import (
    BigInteger, DateTime, ForeignKey,
    Identity, String, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (
    CheckConstraint(
        "status IN ('held', 'confirmed', 'cancelled', 'expired')",
        name="ck_reservations_status"
    ),
    CheckConstraint(
        "status != 'held' OR expires_at IS NOT NULL",
        name="ck_reservations_hold_expiry"
    ),
    Index("ix_reservations_user_id", "user_id"),
    Index("ix_reservations_event_id", "event_id"),
    Index(
        "ix_reservations_status_expiry",
        "status",
        "expires_at"
    ),
    Index(
        "uq_reservations_active_user_event",
        "user_id",
        "event_id",
        unique=True,
        postgresql_where=text(
            "status IN ('held', 'confirmed')"
        )
    ),
)

    reservation_id: Mapped[int] = mapped_column(
        BigInteger, Identity(), primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.user_id")
    )

    event_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("events.event_id")
    )

    status: Mapped[str] = mapped_column(
        String(20), server_default="held"
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )