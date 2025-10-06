from __future__ import annotations

from datetime import datetime
from datetime import timedelta
from typing import Iterable

from fastapi import HTTPException
from sqlalchemy import Select
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..models import Booking
from ..models import NotificationLog
from ..models import NotificationStatus
from ..models import NotificationType

try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
except ImportError:  # pragma: no cover
    SendGridAPIClient = None  # type: ignore
    Mail = None  # type: ignore

try:  # pragma: no cover
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    from backports.zoneinfo import ZoneInfo  # type: ignore


TZ = ZoneInfo(settings.timezone)


def _send_email(subject: str, html_content: str, recipient: str) -> None:
    if not settings.sendgrid_api_key or settings.sendgrid_api_key.startswith("sg_") is False:
        # No API key configured. Surface as an error to ensure operators provide credentials.
        raise HTTPException(status_code=500, detail="Email service not configured")
    if SendGridAPIClient is None or Mail is None:
        raise HTTPException(status_code=500, detail="SendGrid SDK not available")
    message = Mail(
        from_email=settings.email_from,
        to_emails=recipient,
        subject=subject,
        html_content=html_content,
    )
    client = SendGridAPIClient(settings.sendgrid_api_key)
    client.send(message)


def _create_notification(
    db: Session,
    *,
    booking: Booking,
    notif_type: NotificationType,
    scheduled_for: datetime,
) -> NotificationLog:
    notification = NotificationLog(
        id=f"notif_{booking.id}_{notif_type.value}",
        booking_id=booking.id,
        type=notif_type,
        status=NotificationStatus.PENDING,
        scheduled_for=scheduled_for,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def queue_booking_notifications(db: Session, booking: Booking) -> None:
    now = datetime.now(tz=TZ)
    _create_notification(db, booking=booking, notif_type=NotificationType.CONFIRMATION, scheduled_for=now)

    for offset_hours, notif_type in [
        (settings.reminder_offset_hours_1, NotificationType.REMINDER_24H),
        (settings.reminder_offset_hours_2, NotificationType.REMINDER_2H),
    ]:
        scheduled_for = booking.start_at - timedelta(hours=offset_hours)
        if scheduled_for > now:
            _create_notification(db, booking=booking, notif_type=notif_type, scheduled_for=scheduled_for)


def _render_confirmation_html(booking: Booking) -> str:
    start_local = booking.start_at.astimezone(TZ).strftime("%B %d, %Y at %I:%M %p")
    return f"""
        <h2>Serene Spa Appointment Confirmed</h2>
        <p>Hi {booking.customer_name},</p>
        <p>Your appointment is confirmed for {start_local}.</p>
        <p>We look forward to seeing you!</p>
    """


def _render_reminder_html(booking: Booking, notif_type: NotificationType) -> str:
    start_local = booking.start_at.astimezone(TZ).strftime("%B %d, %Y at %I:%M %p")
    if notif_type == NotificationType.REMINDER_24H:
        lead_time = "tomorrow"
    else:
        lead_time = "in about two hours"
    return f"""
        <h2>Appointment Reminder</h2>
        <p>Hi {booking.customer_name},</p>
        <p>This is a friendly reminder that your Serene Spa appointment is {lead_time} at {start_local}.</p>
    """


def _send_notification_email(notification: NotificationLog, booking: Booking) -> None:
    if notification.type == NotificationType.CONFIRMATION:
        subject = "Serene Spa Appointment Confirmed"
        html = _render_confirmation_html(booking)
    else:
        subject = "Serene Spa Appointment Reminder"
        html = _render_reminder_html(booking, notification.type)
    _send_email(subject, html, booking.customer_email)


def process_due_notifications(db: Session) -> None:
    now = datetime.now(tz=TZ)
    stmt: Select[tuple[NotificationLog]] = select(NotificationLog).where(
        NotificationLog.status == NotificationStatus.PENDING,
        NotificationLog.scheduled_for <= now,
    )
    notifications: Iterable[NotificationLog] = db.scalars(stmt).all()
    for notification in notifications:
        booking = db.get(Booking, notification.booking_id)
        if not booking:
            notification.status = NotificationStatus.FAILED
            notification.metadata = "Booking missing"
            continue
        try:
            _send_notification_email(notification, booking)
            notification.status = NotificationStatus.SENT
            notification.sent_at = datetime.now(tz=TZ)
        except HTTPException as exc:
            notification.status = NotificationStatus.FAILED
            notification.metadata = str(exc.detail)
    db.commit()
