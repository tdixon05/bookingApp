from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base


class Business(Base):
    __tablename__ = "business"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    brand_color: Mapped[str] = mapped_column(String(7), nullable=False, default="#0E7490")
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="America/New_York")
    admin_email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    admin_password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
