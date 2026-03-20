from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
import uuid


# ------------------------------
# Create Need Request
# ------------------------------
class CreateNeedRequestDTO(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=2, max_length=500)
    category: str
    # category_id: str
    quantity_needed: int = Field(..., ge=0)
    current_quantity: int = Field(..., ge=0)
    priority: str = Field(..., min_length=2, max_length=20)


# ------------------------------
# Update Need Request
# ------------------------------
class UpdateNeedRequestDTO(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, min_length=2, max_length=500)
    category: Optional[str] = None
    # category_id: Optional[str] = None
    quantity_needed: Optional[int] = Field(None, ge=0)
    current_quantity: Optional[int] = Field(None, ge=0)
    priority: Optional[str] = Field(None, min_length=2, max_length=20)


# ------------------------------
# Need Response
# ------------------------------
class NeedResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    category: str
    # category_id: uuid.UUID
    quantity_needed: int
    quantity_pledged: int
    current_quantity: int
    priority: str
