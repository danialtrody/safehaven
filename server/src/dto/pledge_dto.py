import uuid
from datetime import date

from pydantic import AliasPath, BaseModel, ConfigDict, Field, field_validator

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
    citizen_full_name: str = Field(validation_alias=AliasPath("citizen", "full_name"))
    citizen_phone_number: str = Field(validation_alias=AliasPath("citizen", "phone_number"))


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
# Manager contributors summary
# ------------------------------
class ContributorPledgeStatusCountsDTO(BaseModel):
    active: int
    cancelled: int
    fulfilled: int
    pending: int
    declined: int
    expired: int


class ManagerShelterContributorDTO(BaseModel):
    id: uuid.UUID
    full_name: str
    phone_number: str
    pledge_counts: ContributorPledgeStatusCountsDTO


class ManagerShelterContributorsListResponseDTO(BaseModel):
    contributors: list[ManagerShelterContributorDTO]
