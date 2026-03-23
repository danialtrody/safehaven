from pydantic import BaseModel, Field, ConfigDict
import uuid
from typing import Optional
from src.models.user_model import UserRole
from src.dto.shelter_dto import CreateShelterRequestDTO


# ------------------------------
# Register Request
# ------------------------------
class RegisterRequestDTO(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=50, pattern=r"^[a-zA-Z\s]+$")
    phone_number: str = Field(..., min_length=9, max_length=15, pattern=r"^\+?[0-9]{9,15}$")
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole
    shelter: CreateShelterRequestDTO | None = None


# ------------------------------
# Login Request
# ------------------------------
class LoginRequestDTO(BaseModel):
    phone_number: str = Field(..., pattern=r"^\+?[0-9]{9,15}$")
    password: str = Field(...)


# ------------------------------
# Register Response
# ------------------------------
class RegisterResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    phone_number: str
    role: UserRole
    no_show_count: int = 0


# ------------------------------
# Login Response
# ------------------------------
class LoginResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    phone_number: str
    role: UserRole
    is_blocked: bool
    no_show_count: int
    shelter_id: Optional[uuid.UUID] = None
