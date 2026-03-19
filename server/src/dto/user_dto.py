from pydantic import BaseModel, Field
from typing import Optional


# ------------------------------
# Update Profile Request
# ------------------------------
class UpdateProfileRequestDTO(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=50)
    phone_number: Optional[str] = Field(None, min_length=3, max_length=20)
    password: Optional[str] = Field(None, min_length=8, max_length=128)


# ------------------------------
# Update Profile Response
# ------------------------------
class UpdateProfileResponseDTO(BaseModel):
    id: str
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
    user_id: str
    full_name: str
    phone_number: str
    role: str
    no_show_count: int
    is_blocked: bool
