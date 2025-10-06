from __future__ import annotations

from datetime import time

from pydantic import Field

from .base import BaseModel


class StaffBase(BaseModel):
    name: str
    email: str | None = None
    is_active: bool = True


class StaffCreate(StaffBase):
    id: str | None = None


class StaffUpdate(StaffBase):
    pass


class StaffOut(StaffBase):
    id: str


class AvailabilityRuleBase(BaseModel):
    staff_id: str
    weekday: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class AvailabilityRuleCreate(AvailabilityRuleBase):
    id: str | None = None


class AvailabilityRuleOut(AvailabilityRuleBase):
    id: str
