from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel as PydanticBaseModel


class BaseModel(PydanticBaseModel):
    model_config = {
        "populate_by_name": True,
        "from_attributes": True,
        "json_encoders": {UUID: str, datetime: lambda v: v.isoformat()},
    }
