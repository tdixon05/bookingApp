from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models import Blackout
from ...schemas import BlackoutCreate
from ...schemas import BlackoutOut
from ..deps import RateLimited
from ..deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[BlackoutOut])
def list_blackouts(
    _: None = Depends(RateLimited),
    db: Session = Depends(get_db),
) -> list[BlackoutOut]:
    stmt = select(Blackout)
    return list(db.scalars(stmt))


@router.post("", response_model=BlackoutOut)
def create_blackout(
    payload: BlackoutCreate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> BlackoutOut:
    if db.scalar(select(Blackout).where(Blackout.date == payload.date)):
        raise HTTPException(status_code=400, detail="Date already blacked out")
    blackout = Blackout(
        id=payload.id or str(uuid4()),
        date=payload.date,
        reason=payload.reason,
    )
    db.add(blackout)
    db.commit()
    db.refresh(blackout)
    return blackout
