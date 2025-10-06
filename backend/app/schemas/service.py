from __future__ import annotations

from .base import BaseModel


class ServiceBase(BaseModel):
    name: str
    duration_minutes: int
    price_cents: int
    description: str | None = None
    is_active: bool = True


class ServiceCreate(ServiceBase):
    id: str | None = None


class ServiceUpdate(ServiceBase):
    pass


class ServiceOut(ServiceBase):
    id: str
