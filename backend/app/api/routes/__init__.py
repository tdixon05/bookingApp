from fastapi import APIRouter

from . import auth
from . import availability
from . import blackouts
from . import bookings
from . import services
from . import staff

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(services.router, prefix="/services", tags=["services"])
router.include_router(staff.router, prefix="/staff", tags=["staff"])
router.include_router(availability.router, prefix="/availability-rules", tags=["availability"])
router.include_router(blackouts.router, prefix="/blackouts", tags=["blackouts"])
router.include_router(bookings.router, prefix="/bookings", tags=["bookings"])
