from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from src.services.need_service import NeedService, get_need_service
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO
from src.dependencies.auth import get_current_user
from src.exceptions import PermissionDeniedException

router = APIRouter(prefix="/shelters/{shelter_id}/needs", tags=["Needs"])


# ------------------------------
# POST /shelters/{shelter_id}/needs — MANAGER only
# ------------------------------
@router.post("", response_model=NeedResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_need(
    shelter_id: UUID,
    data: CreateNeedRequestDTO,
    current_user_id: UUID = Depends(get_current_user),
    service: NeedService = Depends(get_need_service),
):
    try:
        # If working with category_id:
        # data.category_id = "uuid-value"
        return await service.create_need(shelter_id, current_user_id, data)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
