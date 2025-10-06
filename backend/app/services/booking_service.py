from __future__ import annotations

import secrets
from datetime import datetime
from datetime import timedelta

from fastapi import HTTPException
from fastapi import status
from sqlalchemy import and_
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..models import Blackout
from ..models import Booking
from ..models import BookingStatus
from ..models import NotificationStatus
from ..models import NotificationType
from ..models import Service
from ..models import Staff
from ..schemas import BookingCreate

try:  # pragma: no cover
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    from backports.zoneinfo import ZoneInfo  # type: ignore


TZ = ZoneInfo(settings.timezone)


def _ensure_service_and_staff(db: Session, payload: BookingCreate) -> tuple[Service, Staff]:
    service = db.get(Service, payload.service_id)
    if not service or not service.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")

    staff = db.get(Staff, payload.staff_id)
    if not staff or not staff.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff not found")

    return service, staff


def _localize(dt: datetime) -> datetime:
    if dt.tzinfo:
        return dt.astimezone(TZ)
    return dt.replace(tzinfo=TZ)


def _validate_slot(db: Session, payload: BookingCreate, duration_minutes: int) -> tuple[datetime, datetime]:
    start_at = _localize(payload.start_at)
    end_at = start_at + timedelta(minutes=duration_minutes)

    blackout_stmt = select(Blackout).where(Blackout.date == start_at.date())
    if db.scalar(blackout_stmt):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Selected day is unavailable")

    overlap_stmt = select(Booking).where(
        and_(
            Booking.staff_id == payload.staff_id,
            Booking.status == BookingStatus.CONFIRMED,
            Booking.start_at < end_at,
            Booking.end_at > start_at,
        )
    )
    if db.scalar(overlap_stmt):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Time slot already booked")

    return start_at, end_at


def create_booking(db: Session, payload: BookingCreate) -> Booking:
    service, staff = _ensure_service_and_staff(db, payload)
    start_at, end_at = _validate_slot(db, payload, service.duration_minutes)

    booking = Booking(
        id=secrets.token_urlsafe(16),
        service_id=service.id,
        staff_id=staff.id,
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        start_at=start_at,
        end_at=end_at,
        status=BookingStatus.CONFIRMED,
        cancel_token=secrets.token_urlsafe(32),
        reschedule_token=secrets.token_urlsafe(32),
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def cancel_booking(db: Session, booking_id: str, token: str) -> Booking:
    booking = db.get(Booking, booking_id)
    if not booking or booking.cancel_token != token:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    booking.status = BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return booking


def reschedule_booking(db: Session, booking_id: str, token: str, start_at: datetime) -> Booking:
    booking = db.get(Booking, booking_id)
    if not booking or booking.reschedule_token != token:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    payload = BookingCreate(
        service_id=booking.service_id,
        staff_id=booking.staff_id,
        customer_name=booking.customer_name,
        customer_email=booking.customer_email,
        start_at=start_at,
    )
    service, _ = _ensure_service_and_staff(db, payload)
    start_at_new, end_at_new = _validate_slot(db, payload, service.duration_minutes)

    booking.start_at = start_at_new
    booking.end_at = end_at_new
    booking.status = BookingStatus.CONFIRMED

    for notification in booking.notifications:
        if notification.status != NotificationStatus.PENDING:
            continue
        if notification.type == NotificationType.CONFIRMATION:
            notification.scheduled_for = datetime.now(tz=TZ)
        elif notification.type == NotificationType.REMINDER_24H:
            notification.scheduled_for = booking.start_at - timedelta(hours=settings.reminder_offset_hours_1)
        elif notification.type == NotificationType.REMINDER_2H:
            notification.scheduled_for = booking.start_at - timedelta(hours=settings.reminder_offset_hours_2)

    db.commit()
    db.refresh(booking)
    return booking
