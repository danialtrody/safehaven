from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import String, ForeignKey, UniqueConstraint, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import BaseEntity

if TYPE_CHECKING:
    from src.models.user_model import User
    from src.models.shelter_model import Shelter


# ------------------------------
# Shelter Block Model
# ------------------------------
class ShelterBlock(BaseEntity):
    __tablename__ = "shelter_blocks"
    __table_args__ = (
        UniqueConstraint("shelter_id", "citizen_id", name="uq_shelter_citizen_block"),
    )

    shelter_id: Mapped[str] = mapped_column(String(36), ForeignKey("shelters.id"), nullable=False)
    citizen_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    shelter: Mapped["Shelter"] = relationship("Shelter")
    citizen: Mapped["User"] = relationship("User")
