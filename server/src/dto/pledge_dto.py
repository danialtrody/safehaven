import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.models.pledge_model import PledgeStatus


# ------------------------------
# Create Pledge Request
# ------------------------------
class CreatePledgeRequestDTO(BaseModel):
    quantity: int = Field(..., ge=1)
    deadline: date

    @field_validator("deadline")
    @classmethod
    def deadline_must_be_future(cls, deadline_value: date) -> date:
        if deadline_value <= date.today():
            raise ValueError("deadline must be a future date")
        return deadline_value


# ------------------------------
# Pledge Response
# ------------------------------
class PledgeResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    citizen_id: uuid.UUID
    need_id: uuid.UUID
    quantity: int
    overflow_quantity: int
    status: PledgeStatus
    deadline: date


# ------------------------------
# Review Overflow Request (MANAGER)
# ------------------------------
class ReviewOverflowRequestDTO(BaseModel):
    accepted_quantity: int = Field(..., ge=0)
