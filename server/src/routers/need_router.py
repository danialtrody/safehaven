from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from src.services.need_service import NeedService, get_need_service
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO
from src.dependencies.auth import require_role
from src.models.user_model import User, UserRole
from src.exceptions import PermissionDeniedException, CategoryNotFoundException

router = APIRouter(prefix="/shelters/{shelter_id}/needs", tags=["Needs"])
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# POST /shelters/{shelter_id}/needs — MANAGER only
# ------------------------------
@router.post("", response_model=NeedResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_need(
    shelter_id: UUID,
    data: CreateNeedRequestDTO,
    current_user: User = Depends(_require_manager),
    service: NeedService = Depends(get_need_service),
):
    try:
        return await service.create_need(shelter_id, UUID(current_user.id), data)
    except CategoryNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
