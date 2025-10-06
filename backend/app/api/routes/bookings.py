from __future__ import annotations

import logging

from fastapi import APIRouter
from fastapi import BackgroundTasks
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy import Select
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import SessionLocal
from ...core.database import get_db
from ...models import Booking
from ...models import Service
from ...models import Staff
from ...schemas import AvailabilityRequest
from ...schemas import AvailabilitySlot
from ...schemas import BookingCreate
from ...schemas import BookingListItem
from ...schemas import BookingOut
from ...schemas import BookingRescheduleRequest
from ...schemas import BookingTokenRequest
from ..deps import RateLimited
from ..deps import get_current_admin
from ...services.availability_service import get_availability
from ...services.booking_service import cancel_booking
from ...services.booking_service import create_booking
from ...services.booking_service import reschedule_booking
from ...services.notification_service import process_due_notifications
from ...services.notification_service import queue_booking_notifications

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/availability", response_model=list[AvailabilitySlot])
def check_availability(
    payload: AvailabilityRequest,
    _: None = Depends(RateLimited),
    db: Session = Depends(get_db),
) -> list[AvailabilitySlot]:
    service = db.get(Service, payload.service_id)
    if not service or not service.is_active:
        raise HTTPException(status_code=404, detail="Service not found")
    return get_availability(
        db,
        service_id=payload.service_id,
        from_date=payload.date_range.from_,
        to_date=payload.date_range.to,
    )


@router.get("", response_model=list[BookingListItem])
def list_bookings(
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> list[BookingListItem]:
    stmt: Select[tuple[Booking, Service, Staff]] = (
        select(Booking, Service, Staff)
        .join(Service, Booking.service_id == Service.id)
        .join(Staff, Booking.staff_id == Staff.id)
        .order_by(Booking.start_at.desc())
    )
    results = []
    for booking, service, staff in db.execute(stmt):
        results.append(
            BookingListItem(
                id=booking.id,
                service_id=booking.service_id,
                staff_id=booking.staff_id,
                customer_name=booking.customer_name,
                customer_email=booking.customer_email,
                start_at=booking.start_at,
                end_at=booking.end_at,
                status=booking.status.value,
                cancel_token=booking.cancel_token,
                reschedule_token=booking.reschedule_token,
                service_name=service.name,
                staff_name=staff.name,
            )
        )
    return results


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking_endpoint(
    payload: BookingCreate,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
) -> BookingOut:
    booking = create_booking(db, payload)
    queue_booking_notifications(db, booking)

    def _send_confirmation() -> None:
        with SessionLocal() as session:
            try:
                process_due_notifications(session)
            except HTTPException as exc:
                logger.warning("Email send failed: %s", exc.detail)

    background.add_task(_send_confirmation)

    return BookingOut(
        id=booking.id,
        service_id=booking.service_id,
        staff_id=booking.staff_id,
        customer_name=booking.customer_name,
        customer_email=booking.customer_email,
        start_at=booking.start_at,
        end_at=booking.end_at,
        status=booking.status.value,
        cancel_token=booking.cancel_token,
        reschedule_token=booking.reschedule_token,
    )


@router.post("/{booking_id}/cancel", response_model=dict)
def cancel_booking_endpoint(
    booking_id: str,
    payload: BookingTokenRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    booking = cancel_booking(db, booking_id, payload.token)
    return {"id": booking.id, "status": booking.status.value}


@router.post("/{booking_id}/reschedule", response_model=BookingOut)
def reschedule_booking_endpoint(
    booking_id: str,
    payload: BookingRescheduleRequest,
    db: Session = Depends(get_db),
) -> BookingOut:
    booking = reschedule_booking(db, booking_id, payload.token, payload.start_at)
    return BookingOut(
        id=booking.id,
        service_id=booking.service_id,
        staff_id=booking.staff_id,
        customer_name=booking.customer_name,
        customer_email=booking.customer_email,
        start_at=booking.start_at,
        end_at=booking.end_at,
        status=booking.status.value,
        cancel_token=booking.cancel_token,
        reschedule_token=booking.reschedule_token,
    )
