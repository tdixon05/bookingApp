from __future__ import annotations

from fastapi import Depends
from fastapi import Request

from ...core.rate_limit import check_rate_limit


def enforce_rate_limit(request: Request) -> None:
    identifier = request.client.host if request.client else "anonymous"
    check_rate_limit(identifier)


def RateLimited(_: None = Depends(enforce_rate_limit)) -> None:
    return None
