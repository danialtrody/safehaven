from sqlalchemy import String, Float, Integer, Boolean, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseEntity
from src.database import Base
import enum
from typing import Optional



# ------------------------------
# Shelter Status Enum
# ------------------------------
class ShelterStatus(str, enum.Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    FULL = "FULL"


# ------------------------------
# Shelter Model
# ------------------------------
class Shelter(Base, BaseEntity):
    __tablename__ = "shelters"

    name: Mapped[str] = mapped_column(String(100), nullable=False)

    street: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[str] = mapped_column(String(50), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(20), nullable=False)

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    max_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[ShelterStatus] = mapped_column(Enum(ShelterStatus), nullable=False, default=ShelterStatus.OPEN)
    is_wheelchair_accessible: Mapped[bool] = mapped_column(Boolean, default=False)
    contact_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    pet_friendly: Mapped[bool] = mapped_column(Boolean, default=False)
    opening_hours: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    manager_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)