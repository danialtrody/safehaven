from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dependencies.pagination import PaginationDep
from src.dependencies.roles import require_citizen, require_manager
from src.dto.pledge_dto import (
    CreatePledgeRequestDTO,
    ManagerShelterContributorsListResponseDTO,
    MyShelterPledgesListResponseDTO,
    PledgesListResponseDTO,
    PledgeStatusResponseDTO,
    UpdatePledgeStatusRequestDTO,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.services.pledge_service import PledgeService, get_pledge_service

router = APIRouter(tags=["Pledges"])


# ------------------------------
# GET /manager/shelters/{shelter_id}/pledges — MANAGER only (all pledges for this shelter)
# ------------------------------
@router.get(
    "/manager/shelters/{shelter_id}/pledges",
    response_model=MyShelterPledgesListResponseDTO,
)
async def list_shelter_pledges_for_management(
    shelter_id: UUID,
    pagination: PaginationDep,
    pledge_status: Optional[PledgeStatus] = Query(default=None, alias="status"),
    category_id: Optional[UUID] = Query(default=None),
    current_user: User = Depends(require_manager),
    service: PledgeService = Depends(get_pledge_service),
):
    return await service.get_shelter_pledges_for_management(
        shelter_id,
        UUID(current_user.id),
        page=pagination.page,
        limit=pagination.limit,
        status=pledge_status,
        category_id=category_id,
    )


# ------------------------------
# GET /manager/pledges/contributors — MANAGER only (all contributors for my shelter)
# ------------------------------
@router.get(
    "/manager/pledges/contributors",
    response_model=ManagerShelterContributorsListResponseDTO,
)
async def get_my_shelter_contributors(
    current_user: User = Depends(require_manager),
    service: PledgeService = Depends(get_pledge_service),
):
    return await service.get_my_shelter_contributors(UUID(current_user.id))


# ------------------------------
# GET /shelters/{shelter_id}/pledges/self — CITIZEN only (my pledges for this shelter)
# ------------------------------
@router.get(
    "/shelters/{shelter_id}/pledges/self",
    response_model=MyShelterPledgesListResponseDTO,
)
async def get_my_pledges_for_shelter(
    shelter_id: UUID,
    pagination: PaginationDep,
    pledge_status: Optional[PledgeStatus] = Query(default=None, alias="status"),
    category_id: Optional[UUID] = Query(default=None),
    current_user: User = Depends(require_citizen),
    service: PledgeService = Depends(get_pledge_service),
):
    return await service.get_my_pledges_for_shelter(
        shelter_id,
        UUID(current_user.id),
        page=pagination.page,
        limit=pagination.limit,
        status=pledge_status,
        category_id=category_id,
    )



# ------------------------------
# POST /shelters/{shelter_id}/needs/{need_id}/pledges — CITIZEN only
# ------------------------------
@router.post(
    "/shelters/{shelter_id}/needs/{need_id}/pledges",
    response_model=PledgesListResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
async def create_pledge(
    shelter_id: UUID,
    need_id: UUID,
    data: CreatePledgeRequestDTO,
    current_user: User = Depends(require_citizen),
    service: PledgeService = Depends(get_pledge_service),
):
    return await service.create_pledge(shelter_id, need_id, UUID(current_user.id), data)


# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/status
# MANAGER or CITIZEN — role-based transition rules enforced in service
# ------------------------------
@router.patch(
    "/shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/status",
    response_model=PledgeStatusResponseDTO,
)
async def update_pledge_status(
    shelter_id: UUID,
    need_id: UUID,
    pledge_id: UUID,
    data: UpdatePledgeStatusRequestDTO,
    current_user: User = Depends(get_authenticated_user_by_jwt),
    service: PledgeService = Depends(get_pledge_service),
):
    return await service.update_pledge_status(
        shelter_id=shelter_id,
        need_id=need_id,
        pledge_id=pledge_id,
        new_status=PledgeStatus(data.status.value),
        current_user_id=UUID(current_user.id),
        current_user_role=current_user.role,
    )
