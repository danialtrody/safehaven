from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid

from src.dto.pagination_dto import PaginatedListDTO


# ------------------------------
# Create Category Request
# ------------------------------
class CreateCategoryRequestDTO(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)


# ------------------------------
# Category Response
# ------------------------------
class CategoryResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str

# ------------------------------
# Categories List Response
# ------------------------------
class CategoriesListResponseDTO(PaginatedListDTO):
    categories: List[CategoryResponseDTO]

