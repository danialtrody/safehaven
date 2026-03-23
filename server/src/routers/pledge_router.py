from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.dependencies.auth import require_role
from src.dto.pledge_dto import CreatePledgeRequestDTO, PledgeResponseDTO, ReviewOverflowRequestDTO
from src.exceptions import (
    NeedNotFoundException,
    NeedFullyPledgedException,
    ShelterNotFoundException,
    PledgeNotFoundException,
    PledgeOverflowAlreadyReviewedException,
    InvalidOverflowQuantityException,
    PermissionDeniedException,
)
from src.models.user_model import User, UserRole
from src.services.pledge_service import PledgeService, get_pledge_service

router = APIRouter(tags=["Pledges"])
_require_citizen = require_role(UserRole.CITIZEN)
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# POST /shelters/{shelter_id}/needs/{need_id}/pledges — CITIZEN only
# ------------------------------
@router.post("/shelters/{shelter_id}/needs/{need_id}/pledges",
             response_model=PledgeResponseDTO,
             status_code=status.HTTP_201_CREATED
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
    except (ShelterNotFoundException, NeedNotFoundException) as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except NeedFullyPledgedException as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/overflow — MANAGER only
# ------------------------------
@router.patch("/shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/overflow",
              response_model=PledgeResponseDTO
              )
async def review_overflow(
    shelter_id: UUID,
    need_id: UUID,
    pledge_id: UUID,
    data: ReviewOverflowRequestDTO,
    current_user: User = Depends(_require_manager),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.review_overflow(shelter_id, need_id, pledge_id, UUID(current_user.id), data)
    except (ShelterNotFoundException, NeedNotFoundException, PledgeNotFoundException) as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    except PledgeOverflowAlreadyReviewedException as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    except InvalidOverflowQuantityException as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error))
