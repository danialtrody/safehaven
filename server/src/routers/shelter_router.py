from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, Query
from src.services.shelter_service import ShelterService, get_shelter_service
from src.dto.shelter_dto import (
    UpdateShelterRequestDTO,
    ShelterResponseDTO,
    SheltersListResponseDTO,
    PledgedSheltersListResponseDTO,
)
from src.models.shelter_model import ShelterStatus
from src.dependencies.pagination import PaginationDep
from src.dependencies.roles import require_citizen, require_manager
from src.models.user_model import User


router = APIRouter(prefix="/shelters", tags=["Shelters"])


# ------------------------------
# GET /shelters — Public
# ------------------------------
@router.get("", response_model=SheltersListResponseDTO)
async def get_shelters(
    pagination: PaginationDep,
    city: Optional[str] = Query(default=None),
    shelter_status: Optional[ShelterStatus] = Query(default=None, alias="status"),
    wheelchair: Optional[bool] = Query(default=None),
    service: ShelterService = Depends(get_shelter_service),
):
    return await service.get_shelters(
        city=city,
        status=shelter_status,
        wheelchair=wheelchair,
        page=pagination.page,
        limit=pagination.limit,
    )


# ------------------------------
# GET /shelters/self/pledged-shelters — CITIZEN only (shelters where I have pledges)
# ------------------------------
@router.get("/self/pledged-shelters", response_model=PledgedSheltersListResponseDTO)
async def get_shelters_where_i_have_pledges(
    pagination: PaginationDep,
    current_user: User = Depends(require_citizen),
    service: ShelterService = Depends(get_shelter_service),
):
    return await service.get_shelters_where_citizen_has_pledges(
        UUID(current_user.id),
        page=pagination.page,
        limit=pagination.limit,
    )


# ------------------------------
# GET /shelters/{shelter_id} — Public
# ------------------------------
@router.get("/{shelter_id}", response_model=ShelterResponseDTO)
async def get_shelter(
    shelter_id: UUID,
    service: ShelterService = Depends(get_shelter_service),
):
    return await service.get_shelter_by_id(shelter_id)


# ------------------------------
# PATCH /shelters/{shelter_id} — MANAGER only
# ------------------------------
@router.patch("/{shelter_id}", response_model=ShelterResponseDTO)
async def update_shelter(
    shelter_id: UUID,
    data: UpdateShelterRequestDTO,
    current_user: User = Depends(require_manager),
    service: ShelterService = Depends(get_shelter_service),
):
    return await service.update_shelter(shelter_id, data, UUID(current_user.id))
