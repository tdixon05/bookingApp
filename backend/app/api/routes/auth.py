from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.rate_limit import check_rate_limit
from ...core.security import create_access_token
from ...core.security import create_refresh_token
from ...core.security import verify_password
from ...models import Business
from ...schemas import LoginRequest
from ...schemas import TokenPair

router = APIRouter()


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenPair:
    identifier = request.client.host if request.client else "login"
    check_rate_limit(f"login:{identifier}")

    stmt = select(Business).where(Business.admin_email == payload.email)
    business = db.scalar(stmt)
    if not business or not verify_password(payload.password, business.admin_password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return TokenPair(
        access_token=create_access_token(business.id),
        refresh_token=create_refresh_token(business.id),
    )
