from __future__ import annotations

from datetime import date
from datetime import time
from uuid import uuid4

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import AvailabilityRule
from app.models import Blackout
from app.models import Business
from app.models import Service
from app.models import Staff

BUSINESS_ID = "serene-spa"
ADMIN_EMAIL = "admin@serenespa.com"
ADMIN_PASSWORD = "change_me"

SERVICES = [
    {"name": "Swedish Massage", "duration_minutes": 60, "price_cents": 8000},
    {"name": "Deep Tissue Massage", "duration_minutes": 90, "price_cents": 12000},
    {"name": "Facial Rejuvenation", "duration_minutes": 45, "price_cents": 7000},
    {"name": "Hot Stone Therapy", "duration_minutes": 60, "price_cents": 9500},
    {"name": "Aromatherapy Massage", "duration_minutes": 30, "price_cents": 5000},
]

STAFF = [
    {"name": "Sophia Green"},
    {"name": "Daniel Rivera"},
    {"name": "Maya Patel"},
]

BLACKOUT_DATES = [date(2025, 10, 20)]


def main() -> None:
    session = SessionLocal()
    try:
        business = session.get(Business, BUSINESS_ID)
        if not business:
            business = Business(
                id=BUSINESS_ID,
                name="Serene Spa",
                brand_color="#0E7490",
                timezone="America/New_York",
                admin_email=ADMIN_EMAIL,
                admin_password_hash=hash_password(ADMIN_PASSWORD),
            )
            session.add(business)
            print("Created business with admin credentials. Remember to change the password.")
        else:
            print("Business already exists. Skipping creation.")

        for service_data in SERVICES:
            stmt = select(Service).where(Service.name == service_data["name"])
            if session.scalar(stmt):
                continue
            service = Service(
                id=str(uuid4()),
                name=service_data["name"],
                duration_minutes=service_data["duration_minutes"],
                price_cents=service_data["price_cents"],
            )
            session.add(service)
            print(f"Seeded service: {service.name}")

        for staff_data in STAFF:
            stmt = select(Staff).where(Staff.name == staff_data["name"])
            staff = session.scalar(stmt)
            if not staff:
                staff = Staff(id=str(uuid4()), name=staff_data["name"])
                session.add(staff)
                session.flush()
                print(f"Seeded staff: {staff.name}")

            for weekday in range(7):
                exists_stmt = select(AvailabilityRule).where(
                    AvailabilityRule.staff_id == staff.id,
                    AvailabilityRule.weekday == weekday,
                )
                if session.scalar(exists_stmt):
                    continue
                availability = AvailabilityRule(
                    id=str(uuid4()),
                    staff_id=staff.id,
                    weekday=weekday,
                    start_time=time(hour=10, minute=0),
                    end_time=time(hour=20, minute=0),
                )
                session.add(availability)

        for blackout_date in BLACKOUT_DATES:
            if session.scalar(select(Blackout).where(Blackout.date == blackout_date)):
                continue
            session.add(
                Blackout(
                    id=str(uuid4()),
                    date=blackout_date,
                    reason="Maintenance",
                )
            )

        session.commit()
        print("Seed complete.")
    finally:
        session.close()


if __name__ == "__main__":
    main()
