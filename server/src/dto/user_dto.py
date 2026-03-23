from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
import uuid

# ------------------------------
# Update Profile Request
# ------------------------------
class UpdateProfileRequestDTO(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=50)
    phone_number: Optional[str] = Field(None, min_length=3, max_length=20, pattern=r"^\+?[0-9]{9,15}$")
    password: Optional[str] = Field(None, min_length=8, max_length=128)


# ------------------------------
# Update Profile Response
# ------------------------------
class UpdateProfileResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    full_name: str
    phone_number: str


# ------------------------------
# Block/Unblock user request
# ------------------------------
class BlockUserRequestDTO(BaseModel):
    is_blocked: bool


# ------------------------------
# Block / Unblock User Response
# ------------------------------
class BlockUserResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    phone_number: str
    role: str
    no_show_count: int
    is_blocked: bool


# ------------------------------
# Record No Show Response
# ------------------------------
class RecordNoShowResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    phone_number: str
    no_show_count: int
    is_blocked: bool
