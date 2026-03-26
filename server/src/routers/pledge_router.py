from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from src.dependencies.auth import require_role
from src.dto.pledge_dto import (
    CreatePledgeRequestDTO,
    ManagerShelterContributorsListResponseDTO,
    MyShelterPledgesListResponseDTO,
    PledgesListResponseDTO,
)
from src.exceptions import (
    NeedNotFoundException,
    NeedFullyPledgedException,
    ShelterNotFoundException,
    PledgePendingAlreadyExistsException,
    PermissionDeniedException,
    CitizenBlockedAtShelterException,
    UserNotFoundException,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.services.pledge_service import PledgeService, get_pledge_service

router = APIRouter(tags=["Pledges"])
_require_citizen = require_role(UserRole.CITIZEN)
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# GET /manager/shelters/{shelter_id}/pledges — MANAGER only (all pledges for this shelter)
# ------------------------------
@router.get(
    "/manager/shelters/{shelter_id}/pledges",
    response_model=MyShelterPledgesListResponseDTO,
)
async def list_shelter_pledges_for_management(
    shelter_id: UUID,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    pledge_status: Optional[PledgeStatus] = Query(default=None, alias="status"),
    current_user: User = Depends(_require_manager),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.get_shelter_pledges_for_management(
            shelter_id,
            UUID(current_user.id),
            page=page,
            limit=limit,
            status=pledge_status,
        )
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))


# ------------------------------
# GET /manager/pledges/contributors — MANAGER only (all contributors for my shelter)
# ------------------------------
@router.get(
    "/manager/pledges/contributors",
    response_model=ManagerShelterContributorsListResponseDTO,
)
async def get_my_shelter_contributors(
    current_user: User = Depends(_require_manager),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.get_my_shelter_contributors(UUID(current_user.id))
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


# ------------------------------
# GET /shelters/{shelter_id}/pledges/self — CITIZEN only (my pledges for this shelter)
# ------------------------------
@router.get(
    "/shelters/{shelter_id}/pledges/self",
    response_model=MyShelterPledgesListResponseDTO,
)
async def get_my_pledges_for_shelter(
    shelter_id: UUID,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    pledge_status: Optional[PledgeStatus] = Query(default=None, alias="status"),
    current_user: User = Depends(_require_citizen),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.get_my_pledges_for_shelter(
            shelter_id,
            UUID(current_user.id),
            page=page,
            limit=limit,
            status=pledge_status,
        )
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))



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
    current_user: User = Depends(_require_citizen),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.create_pledge(shelter_id, need_id, UUID(current_user.id), data)
    except (ShelterNotFoundException, NeedNotFoundException, UserNotFoundException) as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except (NeedFullyPledgedException, PledgePendingAlreadyExistsException) as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    except CitizenBlockedAtShelterException:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

