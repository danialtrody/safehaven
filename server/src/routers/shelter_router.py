from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.services.shelter_service import ShelterService, get_shelter_service
from src.dto.shelter_dto import CreateShelterRequestDTO, ShelterResponseDTO
from src.models.user_model import User, UserRole
from src.dependencies.auth import get_current_user, require_role
from src.exceptions import PermissionDeniedException

router = APIRouter(prefix="/shelters", tags=["Shelters"])


# ------------------------------
# POST /shelters — MANAGER only
# ------------------------------
@router.post("", response_model=ShelterResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_shelter(
    data: CreateShelterRequestDTO,
    current_user_id: UUID = Depends(get_current_user),
    _: bool = Depends(require_role(UserRole.MANAGER)),
    service: ShelterService = Depends(get_shelter_service),
):
    try:
        return await service.create_shelter(data, current_user_id)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))