from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import String, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import BaseEntity
from src.database import Base
import enum

if TYPE_CHECKING:
    from src.models.shelter_model import Shelter
    from src.models.pledge_model import Pledge


# ------------------------------
# User Role Enum
# ------------------------------
class UserRole(str, enum.Enum):
    CITIZEN = "CITIZEN"
    MANAGER = "MANAGER"


# ------------------------------
# User Model
# ------------------------------
class User(Base, BaseEntity):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(50), nullable=False)         
    phone_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)  
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)   
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
      
    shelters: Mapped[list["Shelter"]] = relationship("Shelter", back_populates="manager")
    pledges: Mapped[list["Pledge"]] = relationship("Pledge", back_populates="citizen")