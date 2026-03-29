from fastapi import APIRouter, Depends
from uuid import UUID

from src.services.user_service import get_user_service, UserService
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
)
from src.models.user_model import User
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dependencies.roles import require_manager

router = APIRouter(prefix="/users", tags=["Users"])


# ------------------------------
# Update personal profile (self)
# ------------------------------
@router.patch("/self", response_model=UpdateProfileResponseDTO)
async def update_self(
    data: UpdateProfileRequestDTO,
    current_user: User = Depends(get_authenticated_user_by_jwt),
    service: UserService = Depends(get_user_service),
):
    return await service.update_profile(UUID(current_user.id), data)


# ------------------------------
# Block Or Unblock a specific User
# ------------------------------
@router.patch("/{user_id}/block", response_model=BlockUserResponseDTO)
async def block_user(
    user_id: UUID,
    data: BlockUserRequestDTO,
    current_user: User = Depends(require_manager),
    service: UserService = Depends(get_user_service),
):
    return await service.set_block_status(user_id, UUID(current_user.id), data)
