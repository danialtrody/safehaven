from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from src.models.shelter_model import ShelterStatus
import uuid

# ------------------------------
# Nested address DTO
# ------------------------------
class AddressDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    street: str = Field(..., min_length=2, max_length=100)
    city: str = Field(..., min_length=2, max_length=50)
    zip_code: str = Field(..., pattern=r"^\d{5,10}$")

# ------------------------------
# Create Shelter Request
# ------------------------------
class CreateShelterRequestDTO(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    address: AddressDTO
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    max_capacity: int = Field(..., gt=0)
    status: ShelterStatus
    is_wheelchair_accessible: bool
    contact_phone: str = Field(..., min_length=5, max_length=20, pattern=r"^\+?[0-9]{9,15}$")
    pet_friendly: bool
    opening_hours: Optional[str] = Field(default=None, max_length=100)


# ------------------------------
# Shelter Response
# ------------------------------
class ShelterResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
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


# ------------------------------
# Shelters List Response
# ------------------------------
class SheltersListResponseDTO(BaseModel):
    shelters: List[ShelterResponseDTO]
    page: int
    limit: int
    total: int


class PledgedShelterResponseDTO(ShelterResponseDTO):
    is_blocked: bool


class PledgedSheltersListResponseDTO(BaseModel):
    shelters: List[PledgedShelterResponseDTO]
    page: int
    limit: int
    total: int


# ------------------------------
# Update Shelter Request
# ------------------------------
class UpdateAddressDTO(BaseModel):
    street: Optional[str] = Field(default=None, min_length=2, max_length=100)
    city: Optional[str] = Field(default=None, min_length=2, max_length=50)
    zip_code: Optional[str] = Field(default=None, pattern=r"^\d{5,10}$")


class UpdateShelterRequestDTO(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    address: Optional[UpdateAddressDTO] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    max_capacity: Optional[int] = Field(default=None, gt=0)
    status: Optional[ShelterStatus] = None
    is_wheelchair_accessible: Optional[bool] = None
    contact_phone: Optional[str] = Field(default=None, min_length=5, max_length=20, pattern=r"^\+?[0-9]{9,15}$")
    pet_friendly: Optional[bool] = None
    opening_hours: Optional[str] = Field(default=None, max_length=100)