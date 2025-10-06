from __future__ import annotations

from datetime import date

from .base import BaseModel


class BlackoutBase(BaseModel):
    date: date
    reason: str | None = None


class BlackoutCreate(BlackoutBase):
    id: str | None = None


class BlackoutOut(BlackoutBase):
    id: str
