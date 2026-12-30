from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime,
    model_validator,
    computed_field
)


class EventCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    category: str = Field(min_length=1, max_length=50)
    location: str = Field(min_length=1, max_length=255)

    start_time: AwareDatetime
    end_time: AwareDatetime

    capacity: int = Field(gt=0, le=100000)

    status: Literal["draft", "published"] = "draft"

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

        return self


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_id: int
    organizer_id: int
    title: str
    description: str
    category: str
    location: str
    start_time: datetime
    end_time: datetime
    capacity: int
    reserved_count: int
    status: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def available_seats(self) -> int:
        return self.capacity - self.reserved_count

class EventUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    location: str | None = Field(default=None, min_length=1, max_length=255)

    start_time: AwareDatetime | None = None
    end_time: AwareDatetime | None = None

    capacity: int | None = Field(default=None, gt=0, le=100000)
    status: Literal["draft", "published"] | None = None

    @model_validator(mode="after")
    def validate_update(self):
        changes = self.model_dump(exclude_unset=True)

        if not changes:
            raise ValueError("Provide at least one field to update")

        if any(value is None for value in changes.values()):
            raise ValueError("Updated fields cannot be null")

        return self
class AttendeeResponse(BaseModel):
    reservation_id: int
    user_id: int
    full_name: str
    confirmed_at: datetime | None