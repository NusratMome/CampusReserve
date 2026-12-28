from datetime import datetime
from sqlalchemy import CheckConstraint
from sqlalchemy import UniqueConstraint

from sqlalchemy import (
    BigInteger, DateTime, ForeignKey,
    Identity, Integer, String, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    __table_args__ = (
    UniqueConstraint(
        "user_id",
        "operation",
        "idempotency_key",
        name="uq_idempotency_user_operation_key"
    ),
    CheckConstraint(
        "expires_at > created_at",
        name="ck_idempotency_expiry"
    ),
)

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(), primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.user_id")
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(255)
    )

    operation: Mapped[str] = mapped_column(
        String(100)
    )

    request_hash: Mapped[str] = mapped_column(
        String(64)
    )

    response_status: Mapped[int | None] = mapped_column(
        Integer
    )

    response_body: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )