from __future__ import annotations

import os
from collections.abc import Generator
from datetime import datetime
from datetime import time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from zoneinfo import ZoneInfo

os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("JWT_SECRET", "testsecret")
os.environ.setdefault("SENDGRID_API_KEY", "sg_test_key")
os.environ.setdefault("EMAIL_FROM", "Serene Spa <test@serenespa.com>")
os.environ.setdefault("TIMEZONE", "America/New_York")

from app.core.database import engine
from app.core.security import hash_password
from app.main import app
from app.models import AvailabilityRule
from app.models import Base
from app.models import Blackout
from app.models import Booking
from app.models import BookingStatus
from app.models import Business
from app.models import Service
from app.models import Staff

TZ = ZoneInfo("America/New_York")
TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@pytest.fixture(autouse=True)
def _reset_db() -> Generator[None, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
        session.commit()
    finally:
        session.close()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    from app.core.database import get_db

    def override_get_db() -> Generator[Session, None, None]:
        session = TestingSessionLocal()
        try:
            yield session
            session.commit()
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def seed_business(db_session: Session) -> Business:
    business = Business(
        id="serene-spa",
        name="Serene Spa",
        brand_color="#0E7490",
        timezone="America/New_York",
        admin_email="admin@serenespa.com",
        admin_password_hash=hash_password("change_me"),
    )
    db_session.add(business)
    db_session.commit()
    return business


@pytest.fixture
def seed_catalog(db_session: Session) -> tuple[Service, Staff]:
    service = Service(
        id=str(uuid4()),
        name="Swedish Massage",
        duration_minutes=60,
        price_cents=8000,
    )
    staff = Staff(id=str(uuid4()), name="Sophia Green")
    availability = AvailabilityRule(
        id=str(uuid4()),
        staff_id=staff.id,
        weekday=1,
        start_time=time(10, 0),
        end_time=time(12, 0),
    )
    blackout = Blackout(id=str(uuid4()), date=datetime(2025, 10, 20, tzinfo=TZ).date(), reason="Maintenance")

    db_session.add_all([service, staff, availability, blackout])
    db_session.commit()
    return service, staff


@pytest.fixture(autouse=True)
def disable_email(monkeypatch):
    monkeypatch.setattr("app.services.notification_service._send_email", lambda *args, **kwargs: None)


@pytest.fixture
def existing_booking(db_session: Session, seed_catalog: tuple[Service, Staff]) -> Booking:
    service, staff = seed_catalog
    booking = Booking(
        id="existing",
        service_id=service.id,
        staff_id=staff.id,
        customer_name="Test User",
        customer_email="test@example.com",
        start_at=datetime(2025, 10, 14, 15, 0, tzinfo=TZ),
        end_at=datetime(2025, 10, 14, 16, 0, tzinfo=TZ),
        status=BookingStatus.CONFIRMED,
        cancel_token="cancel_token",
        reschedule_token="resched_token",
    )
    db_session.add(booking)
    db_session.commit()
    return booking
