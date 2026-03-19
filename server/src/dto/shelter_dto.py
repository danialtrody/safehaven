from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from src.models.shelter_model import ShelterStatus


# ------------------------------
# Nested address DTO
# ------------------------------
class AddressDTO(BaseModel):
    street: str
    city: str
    zip_code: str


# ------------------------------
# Create Shelter Request
# ------------------------------
class CreateShelterRequestDTO(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    address: AddressDTO
    latitude: float
    longitude: float
    max_capacity: int = Field(..., gt=0)
    status: ShelterStatus
    is_wheelchair_accessible: bool
    contact_phone: str = Field(..., min_length=5, max_length=20)
    pet_friendly: bool
    opening_hours: Optional[str] = None


# ------------------------------
# Shelter Response
# ------------------------------
class ShelterResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    address: AddressDTO
    latitude: float
    longitude: float
    max_capacity: int
    status: ShelterStatus
    is_wheelchair_accessible: bool
    contact_phone: str
    pet_friendly: bool
    opening_hours: Optional[str] = None