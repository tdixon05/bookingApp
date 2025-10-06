from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router as api_router
from .core.config import settings
from .core.database import SessionLocal
from .core.database import engine
from .models import Base
from .services.notification_service import process_due_notifications

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

scheduler = AsyncIOScheduler()


def _run_notification_poll() -> None:
    with SessionLocal() as session:
        process_due_notifications(session)


@app.on_event("startup")
def on_startup() -> None:
    scheduler.add_job(_run_notification_poll, IntervalTrigger(minutes=1))
    scheduler.start()


@app.on_event("shutdown")
def on_shutdown() -> None:
    scheduler.shutdown(wait=False)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
