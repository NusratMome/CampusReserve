from sqlalchemy import text
from datetime import datetime
from sqlalchemy import CheckConstraint
from sqlalchemy import Index

from sqlalchemy import (
    BigInteger, DateTime, ForeignKey, Identity,
    Integer, String, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
    CheckConstraint(
        "capacity > 0",
        name="ck_events_capacity"
    ),
    CheckConstraint(
        "reserved_count >= 0 AND reserved_count <= capacity",
        name="ck_events_reserved_count"
    ),
    CheckConstraint(
        "end_time > start_time",
        name="ck_events_time_range"
    ),
    CheckConstraint(
        "status IN ('draft', 'published', 'cancelled')",
        name="ck_events_status"
    ),
    CheckConstraint(
        "version >= 1",
        name="ck_events_version"
    ),
        Index("ix_events_start_time", "start_time"),
        Index("ix_events_organizer_id", "organizer_id"),
        Index(
            "uq_events_active_organizer_title_start",
            "organizer_id",
            text("lower(title)"),
            "start_time",
            unique=True,
            postgresql_where=text(
                "status IN ('draft', 'published')"
            )
        ),
)

    event_id: Mapped[int] = mapped_column(
        BigInteger, Identity(), primary_key=True
    )

    organizer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.user_id")
    )

    title: Mapped[str] = mapped_column(String(200))

    description: Mapped[str] = mapped_column(Text)

    category: Mapped[str] = mapped_column(String(50))

    location: Mapped[str] = mapped_column(String(255))

    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    capacity: Mapped[int] = mapped_column(Integer)

    reserved_count: Mapped[int] = mapped_column(
        Integer, server_default="0"
    )

    status: Mapped[str] = mapped_column(
        String(20), server_default="draft"
    )

    version: Mapped[int] = mapped_column(
        Integer, server_default="1"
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