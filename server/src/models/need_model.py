from sqlalchemy import String, Integer, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseEntity
from src.database import Base
import enum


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
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    # category_id: Mapped[str] = mapped_column(String(36), ForeignKey("categories.id"), nullable=False)
    quantity_needed: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_pledged: Mapped[int] = mapped_column(Integer, default=0)
    current_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    priority: Mapped[NeedPriority] = mapped_column(Enum(NeedPriority), nullable=False)

    shelter_id: Mapped[str] = mapped_column(String(36), ForeignKey("shelters.id"), nullable=False)
