from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models import Staff
from ...schemas import StaffCreate
from ...schemas import StaffOut
from ...schemas import StaffUpdate
from ..deps import RateLimited
from ..deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[StaffOut])
def list_staff(
    _: None = Depends(RateLimited),
    db: Session = Depends(get_db),
) -> list[StaffOut]:
    stmt = select(Staff).where(Staff.is_active.is_(True))
    return list(db.scalars(stmt))


@router.post("", response_model=StaffOut)
def create_staff(
    payload: StaffCreate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> StaffOut:
    staff = Staff(
        id=payload.id or str(uuid4()),
        name=payload.name,
        email=payload.email,
        is_active=payload.is_active,
    )
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


@router.put("/{staff_id}", response_model=StaffOut)
def update_staff(
    staff_id: str,
    payload: StaffUpdate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> StaffOut:
    staff = db.get(Staff, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    for field, value in payload.model_dump().items():
        setattr(staff, field, value)
    db.commit()
    db.refresh(staff)
    return staff
