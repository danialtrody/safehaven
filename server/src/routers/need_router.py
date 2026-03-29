from uuid import UUID
from typing import Optional, List

from fastapi import APIRouter, Depends, Query, status

from src.services.need_service import NeedService, get_need_service
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO, NeedsListResponseDTO, UpdateNeedRequestDTO
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dependencies.pagination import PaginationDep
from src.dependencies.roles import require_manager
from src.models.user_model import User
from src.models.need_model import NeedPriority

router = APIRouter(prefix="/shelters/{shelter_id}/needs", tags=["Needs"])


# ------------------------------
# GET /shelters/{shelter_id}/needs — authenticated users
# ------------------------------
@router.get("", response_model=NeedsListResponseDTO)
async def get_shelter_needs(
    shelter_id: UUID,
    pagination: PaginationDep,
    category_id: Optional[List[UUID]] = Query(default=None),
    priority: Optional[NeedPriority] = Query(default=None),
    current_user: User = Depends(get_authenticated_user_by_jwt),
    service: NeedService = Depends(get_need_service),
):
    return await service.get_shelter_needs(
        shelter_id,
        category_ids=category_id,
        priority=priority,
        page=pagination.page,
        limit=pagination.limit,
        current_user_id=UUID(current_user.id),
        current_user_role=current_user.role,
    )


# ------------------------------
# POST /shelters/{shelter_id}/needs — MANAGER only
# ------------------------------
@router.post("", response_model=NeedResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_need(
    shelter_id: UUID,
    data: CreateNeedRequestDTO,
    current_user: User = Depends(require_manager),
    service: NeedService = Depends(get_need_service),
):
    return await service.create_need(shelter_id, UUID(current_user.id), data)



# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id} — MANAGER only
# ------------------------------
@router.patch("/{need_id}", response_model=NeedResponseDTO)
async def update_need(
    shelter_id: UUID,
    need_id: UUID,
    data: UpdateNeedRequestDTO,
    current_user: User = Depends(require_manager),
    service: NeedService = Depends(get_need_service),
):
    return await service.update_need(shelter_id, need_id, UUID(current_user.id), data)


# ------------------------------
# DELETE /shelters/{shelter_id}/needs/{need_id} — MANAGER only
# ------------------------------
@router.delete("/{need_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_need(
    shelter_id: UUID,
    need_id: UUID,
    current_user: User = Depends(require_manager),
    service: NeedService = Depends(get_need_service),
):
    await service.delete_need(shelter_id, need_id, UUID(current_user.id))
