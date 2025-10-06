from __future__ import annotations

import time
from collections import defaultdict
from typing import Dict, Tuple

from fastapi import HTTPException
from starlette import status

from .config import settings

# Stores (timestamp, count) tuples keyed by identifier.
_rate_state: Dict[str, Tuple[float, int]] = defaultdict(lambda: (0.0, 0))


def check_rate_limit(identifier: str) -> None:
    window = 60.0
    now = time.time()
    last_ts, count = _rate_state[identifier]
    if now - last_ts > window:
        # Reset the window
        _rate_state[identifier] = (now, 1)
        return
    if count + 1 > settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Try again later.",
        )
    _rate_state[identifier] = (last_ts, count + 1)
