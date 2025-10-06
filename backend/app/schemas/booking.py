from __future__ import annotations

from datetime import date
from datetime import datetime

from pydantic import Field

from .base import BaseModel


class DateRange(BaseModel):
    from_: date = Field(alias="from")
    to: date


class AvailabilityRequest(BaseModel):
    service_id: str
    date_range: DateRange


class AvailabilitySlot(BaseModel):
    staff_id: str
    staff_name: str
    start_at: datetime
    end_at: datetime


class BookingCreate(BaseModel):
    service_id: str
    staff_id: str
    customer_name: str
    customer_email: str
    start_at: datetime


class BookingOut(BaseModel):
    id: str
    service_id: str
    staff_id: str
    customer_name: str
    customer_email: str
    start_at: datetime
    end_at: datetime
    status: str
    cancel_token: str
    reschedule_token: str


class BookingListItem(BookingOut):
    service_name: str
    staff_name: str


class BookingUpdateRequest(BaseModel):
    start_at: datetime


class BookingCancelled(BaseModel):
    id: str
    status: str


class BookingTokenRequest(BaseModel):
    token: str


class BookingRescheduleRequest(BookingTokenRequest):
    start_at: datetime
