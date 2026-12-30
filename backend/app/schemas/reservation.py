from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: int = Field(ge=1, le=2**63 - 1)
    mode: Literal["confirm"] = "confirm"


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    reservation_id: int
    user_id: int
    event_id: int
    status: Literal[
        "held", "confirmed", "cancelled", "expired"
    ]

    expires_at: datetime | None
    confirmed_at: datetime | None
    cancelled_at: datetime | None

    created_at: datetime
    updated_at: datetime