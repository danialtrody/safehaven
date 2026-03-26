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
    status: PledgeStatus
    deadline: date


# ------------------------------
# Pledges List Response
# ------------------------------
class PledgesListResponseDTO(BaseModel):
    pledges: list[PledgeResponseDTO]


# ------------------------------
# My pledges for a shelter (paginated)
# ------------------------------
class MyShelterPledgesListResponseDTO(BaseModel):
    pledges: list[PledgeResponseDTO]
    page: int
    limit: int
    total: int


# ------------------------------
# Update Pledge Status Request
# ------------------------------
class UpdatePledgeStatusRequestDTO(BaseModel):
    status: PledgeStatus

    @field_validator("status")
    @classmethod
    def status_cannot_be_expired(cls, status: PledgeStatus) -> PledgeStatus:
        if status == PledgeStatus.EXPIRED:
            raise ValueError("status cannot be EXPIRED")
        return status


# ------------------------------
# Pledge Status Response (id + status only)
# ------------------------------
class PledgeStatusResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: PledgeStatus
