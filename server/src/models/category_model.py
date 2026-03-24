from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import BaseEntity
from src.database import Base

if TYPE_CHECKING:
    from src.models.need_model import Need


# ------------------------------
# Category Model
# ------------------------------
class Category(Base, BaseEntity):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    needs: Mapped[list["Need"]] = relationship("Need", back_populates="category")
