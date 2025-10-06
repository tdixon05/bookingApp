from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from zoneinfo import ZoneInfo

from app.models import Booking

TZ = ZoneInfo("America/New_York")


def test_check_availability(client: TestClient, seed_catalog: tuple, seed_business) -> None:  # type: ignore[type-arg]
    service, staff = seed_catalog
    response = client.post(
        "/api/v1/bookings/availability",
        json={
            "service_id": service.id,
            "date_range": {"from": "2025-10-14", "to": "2025-10-14"},
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["staff_id"] == staff.id


def test_booking_creation(client: TestClient, db_session: Session, seed_catalog: tuple, seed_business) -> None:
    service, staff = seed_catalog
    payload = {
        "service_id": service.id,
        "staff_id": staff.id,
        "customer_name": "Jane Doe",
        "customer_email": "jane@example.com",
        "start_at": "2025-10-14T10:00:00-04:00",
    }
    response = client.post("/api/v1/bookings", json=payload)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["customer_email"] == "jane@example.com"
    db_session.expire_all()
    stored = db_session.get(Booking, data["id"])
    assert stored is not None
    assert stored.start_at.astimezone(TZ).hour == 10


def test_admin_login(client: TestClient, seed_business) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@serenespa.com", "password": "change_me"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_cancel_booking(client: TestClient, existing_booking: Booking) -> None:
    response = client.post(
        f"/api/v1/bookings/{existing_booking.id}/cancel",
        json={"token": existing_booking.cancel_token},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_reschedule_booking(client: TestClient, existing_booking: Booking) -> None:
    new_start = datetime(2025, 10, 14, 11, 0, tzinfo=TZ).isoformat()
    response = client.post(
        f"/api/v1/bookings/{existing_booking.id}/reschedule",
        json={"token": existing_booking.reschedule_token, "start_at": new_start},
    )
    assert response.status_code == 200
    assert response.json()["start_at"].startswith("2025-10-14T11")
