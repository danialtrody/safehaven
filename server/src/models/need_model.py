from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import String, Integer, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import BaseEntity
from src.database import Base
import enum

if TYPE_CHECKING:
    from src.models.category_model import Category
    from src.models.shelter_model import Shelter
    from src.models.pledge_model import Pledge


# ------------------------------
# Need Priority Enum
# ------------------------------
class NeedPriority(str, enum.Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ------------------------------
# Need Model
# ------------------------------
class Need(Base, BaseEntity):
    __tablename__ = "needs"

    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    category_id: Mapped[str] = mapped_column(String(36), ForeignKey("categories.id"), nullable=False)
    quantity_needed: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_pledged: Mapped[int] = mapped_column(Integer, default=0)
    current_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    priority: Mapped[NeedPriority] = mapped_column(Enum(NeedPriority), nullable=False)

    shelter_id: Mapped[str] = mapped_column(String(36), ForeignKey("shelters.id"), nullable=False)
    category: Mapped["Category"] = relationship("Category", back_populates="needs")
    shelter: Mapped["Shelter"] = relationship("Shelter", back_populates="needs")
    pledges: Mapped[list["Pledge"]] = relationship("Pledge", back_populates="need")
