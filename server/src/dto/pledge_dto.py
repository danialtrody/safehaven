import uuid
from datetime import date

from pydantic import AliasPath, BaseModel, ConfigDict, Field, field_validator

from src.dto.pagination_dto import PaginatedListDTO
from src.models.pledge_model import PledgeStatus


# ------------------------------
# Create Pledge Request
# ------------------------------
class CreatePledgeRequestDTO(BaseModel):
    quantity: int = Field(..., ge=1, le=1_000_000)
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
    full_name: str = Field(validation_alias=AliasPath("citizen", "full_name"))
    phone_number: str = Field(validation_alias=AliasPath("citizen", "phone_number"))
    need_title: str = Field(validation_alias=AliasPath("need", "title"))


# ------------------------------
# Pledges List Response
# ------------------------------
class PledgesListResponseDTO(BaseModel):
    pledges: list[PledgeResponseDTO]


# ------------------------------
# My pledges for a shelter (paginated)
# ------------------------------
class MyShelterPledgesListResponseDTO(PaginatedListDTO):
    pledges: list[PledgeResponseDTO]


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
    is_blocked: bool
    pledge_counts: ContributorPledgeStatusCountsDTO


class ManagerShelterContributorsListResponseDTO(BaseModel):
    contributors: list[ManagerShelterContributorDTO]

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

