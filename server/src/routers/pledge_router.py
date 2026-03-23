from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.dependencies.auth import require_role
from src.dto.pledge_dto import CreatePledgeRequestDTO, PledgeResponseDTO
from src.exceptions import NeedNotFoundException, ShelterNotFoundException
from src.models.user_model import User, UserRole
from src.services.pledge_service import PledgeService, get_pledge_service

router = APIRouter(prefix="/shelters/{shelter_id}/needs/{need_id}/pledges", tags=["Pledges"])
_require_citizen = require_role(UserRole.CITIZEN)


# ------------------------------
# POST /shelters/{shelter_id}/needs/{need_id}/pledges — CITIZEN only
# ------------------------------
@router.post("", response_model=PledgeResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_pledge(
    shelter_id: UUID,
    need_id: UUID,
    data: CreatePledgeRequestDTO,
    current_user: User = Depends(_require_citizen),
    service: PledgeService = Depends(get_pledge_service),
):
    try:
        return await service.create_pledge(shelter_id, need_id, UUID(current_user.id), data)
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except NeedNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
