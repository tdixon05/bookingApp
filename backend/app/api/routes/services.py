from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models import Service
from ...schemas import ServiceCreate
from ...schemas import ServiceOut
from ...schemas import ServiceUpdate
from ..deps import RateLimited
from ..deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[ServiceOut])
def list_services(
    _: None = Depends(RateLimited),
    db: Session = Depends(get_db),
) -> list[ServiceOut]:
    stmt = select(Service).where(Service.is_active.is_(True))
    return list(db.scalars(stmt))


@router.post("", response_model=ServiceOut)
def create_service(
    payload: ServiceCreate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> ServiceOut:
    service = Service(
        id=payload.id or str(uuid4()),
        name=payload.name,
        duration_minutes=payload.duration_minutes,
        price_cents=payload.price_cents,
        description=payload.description,
        is_active=payload.is_active,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.put("/{service_id}", response_model=ServiceOut)
def update_service(
    service_id: str,
    payload: ServiceUpdate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> ServiceOut:
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    for field, value in payload.model_dump().items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service
