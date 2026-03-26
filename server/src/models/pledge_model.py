from __future__ import annotations
import enum
from typing import TYPE_CHECKING
from datetime import date

from sqlalchemy import String, Integer, ForeignKey, Enum, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import BaseEntity

if TYPE_CHECKING:
    from src.models.user_model import User
    from src.models.need_model import Need
    from src.models.shelter_model import Shelter


# ------------------------------
# Pledge Status Enum
# ------------------------------
class PledgeStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    FULFILLED = "FULFILLED"
    PENDING = "PENDING"
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"


# ------------------------------
# Pledge Model
# ------------------------------
class Pledge(BaseEntity):
    __tablename__ = "pledges"

    citizen_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    need_id: Mapped[str] = mapped_column(String(36), ForeignKey("needs.id"), nullable=False)
    shelter_id: Mapped[str] = mapped_column(String(36), ForeignKey("shelters.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[PledgeStatus] = mapped_column(
        Enum(PledgeStatus), nullable=False, default=PledgeStatus.ACTIVE, server_default=PledgeStatus.ACTIVE.value
    )
    deadline: Mapped[date] = mapped_column(Date, nullable=False)

    citizen: Mapped["User"] = relationship("User", back_populates="pledges")
    need: Mapped["Need"] = relationship("Need", back_populates="pledges")
    shelter: Mapped["Shelter"] = relationship("Shelter", back_populates="pledges")
