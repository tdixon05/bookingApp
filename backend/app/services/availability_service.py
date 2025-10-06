from __future__ import annotations

from datetime import date
from datetime import datetime
from datetime import timedelta
from typing import Iterable
from typing import List

from sqlalchemy import Select
from sqlalchemy import and_
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..models import AvailabilityRule
from ..models import Blackout
from ..models import Booking
from ..models import BookingStatus
from ..models import Service
from ..models import Staff
from ..schemas import AvailabilitySlot

try:  # Python >=3.9
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    from backports.zoneinfo import ZoneInfo  # type: ignore


TZ = ZoneInfo(settings.timezone)


def daterange(start_date: date, end_date: date) -> Iterable[date]:
    current = start_date
    while current <= end_date:
        yield current
        current += timedelta(days=1)


def overlaps(start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime) -> bool:
    return max(start_a, start_b) < min(end_a, end_b)


def get_availability(
    db: Session,
    service_id: str,
    from_date: date,
    to_date: date,
) -> List[AvailabilitySlot]:
    service = db.get(Service, service_id)
    if not service or not service.is_active:
        return []

    staff_members = db.scalars(select(Staff).where(Staff.is_active.is_(True))).all()
    rules = db.scalars(select(AvailabilityRule)).all()
    rules_by_staff = {}
    for rule in rules:
        rules_by_staff.setdefault(rule.staff_id, []).append(rule)

    blackout_dates = {b.date for b in db.scalars(select(Blackout)).all()}

    results: List[AvailabilitySlot] = []

    for day in daterange(from_date, to_date):
        if day in blackout_dates:
            continue
        for staff in staff_members:
            staff_rules = [r for r in rules_by_staff.get(staff.id, []) if r.weekday == day.weekday()]
            if not staff_rules:
                continue

            # Fetch bookings for the staff on this day lazily to avoid extra queries
            day_start = datetime.combine(day, datetime.min.time(), tzinfo=TZ)
            day_end = day_start + timedelta(days=1)
            stmt: Select[tuple[Booking]] = select(Booking).where(
                and_(
                    Booking.staff_id == staff.id,
                    Booking.status == BookingStatus.CONFIRMED,
                    Booking.start_at < day_end,
                    Booking.end_at > day_start,
                )
            )
            bookings = list(db.scalars(stmt))

            for rule in staff_rules:
                start_dt = datetime.combine(day, rule.start_time, tzinfo=TZ)
                end_bound = datetime.combine(day, rule.end_time, tzinfo=TZ)
                slot_start = start_dt
                slot_delta = timedelta(minutes=service.duration_minutes)

                while slot_start + slot_delta <= end_bound:
                    slot_end = slot_start + slot_delta
                    if all(
                        not overlaps(slot_start, slot_end, booking.start_at, booking.end_at)
                        for booking in bookings
                    ):
                        results.append(
                            AvailabilitySlot(
                                staff_id=staff.id,
                                staff_name=staff.name,
                                start_at=slot_start.astimezone(TZ),
                                end_at=slot_end.astimezone(TZ),
                            )
                        )
                    slot_start += slot_delta
    return sorted(results, key=lambda slot: (slot.start_at, slot.staff_name))
