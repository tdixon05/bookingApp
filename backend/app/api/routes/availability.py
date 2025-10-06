from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models import AvailabilityRule
from ...models import Staff
from ...schemas import AvailabilityRuleCreate
from ...schemas import AvailabilityRuleOut
from ..deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[AvailabilityRuleOut])
def list_rules(db: Session = Depends(get_db)) -> list[AvailabilityRuleOut]:
    stmt = select(AvailabilityRule)
    return list(db.scalars(stmt))


@router.post("", response_model=AvailabilityRuleOut)
def create_rule(
    payload: AvailabilityRuleCreate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> AvailabilityRuleOut:
    if not db.get(Staff, payload.staff_id):
        raise HTTPException(status_code=404, detail="Staff not found")

    rule = AvailabilityRule(
        id=payload.id or str(uuid4()),
        staff_id=payload.staff_id,
        weekday=payload.weekday,
        start_time=payload.start_time,
        end_time=payload.end_time,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(
    rule_id: str,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> None:
    rule = db.get(AvailabilityRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    db.delete(rule)
    db.commit()
