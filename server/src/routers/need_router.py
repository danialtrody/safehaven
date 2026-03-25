from uuid import UUID
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.services.need_service import NeedService, get_need_service
from src.dto.need_dto import (
    CreateNeedRequestDTO,
    UpdateNeedRequestDTO,
    NeedResponseDTO,
    NeedsListResponseDTO,
)
from src.dependencies.auth import require_role, extract_user_id_from_jwt
from src.models.user_model import User, UserRole
from src.models.need_model import NeedPriority
from src.exceptions import (
    PermissionDeniedException,
    CategoryNotFoundException,
    ShelterNotFoundException,
    NeedNotFoundException,
)

router = APIRouter(prefix="/shelters/{shelter_id}/needs", tags=["Needs"])
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# GET /shelters/{shelter_id}/needs — authenticated users
# ------------------------------
@router.get("", response_model=NeedsListResponseDTO)
async def get_shelter_needs(
    shelter_id: UUID,
    category_id: Optional[List[UUID]] = Query(default=None),
    priority: Optional[NeedPriority] = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _current_user_id: UUID = Depends(extract_user_id_from_jwt),
    service: NeedService = Depends(get_need_service),
):
    try:
        return await service.get_shelter_needs(
            shelter_id,
            category_ids=category_id,
            priority=priority,
            page=page,
            limit=limit,
        )
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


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
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except CategoryNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))



# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id} — MANAGER only
# ------------------------------
@router.patch("/{need_id}", response_model=NeedResponseDTO)
async def update_need(
    shelter_id: UUID,
    need_id: UUID,
    data: UpdateNeedRequestDTO,
    current_user: User = Depends(_require_manager),
    service: NeedService = Depends(get_need_service),
):
    try:
        return await service.update_need(shelter_id, need_id, UUID(current_user.id), data)
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except NeedNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except CategoryNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
