from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
import uuid
from src.dto.pagination_dto import PaginatedListDTO
from src.models.need_model import NeedPriority


# ------------------------------
# Create Need Request
# ------------------------------
class CreateNeedRequestDTO(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=2, max_length=500)
    category_id: uuid.UUID
    quantity_needed: int = Field(..., gt=0)
    current_quantity: int = Field(..., ge=0)
    priority: NeedPriority


# ------------------------------
# Update Need Request
# ------------------------------
class UpdateNeedRequestDTO(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, min_length=2, max_length=500)
    category_id: Optional[uuid.UUID] = None
    quantity_needed: Optional[int] = Field(None, gt=0)
    current_quantity: Optional[int] = Field(None, ge=0)
    priority: Optional[NeedPriority] = None


# ------------------------------
# Need Response
# ------------------------------
class NeedResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    category_id: uuid.UUID
    quantity_needed: int
    quantity_pledged: int
    current_quantity: int
    priority: NeedPriority


# ------------------------------
# Need Category Response
# ------------------------------
class NeedCategoryResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


# ------------------------------
# Needs List Response
# ------------------------------
class NeedsListResponseDTO(PaginatedListDTO):
    needs: List[NeedResponseDTO]
    categories: List[NeedCategoryResponseDTO]
