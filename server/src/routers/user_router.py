from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID

from src.services.user_service import get_user_service, UserService
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
    RecordNoShowResponseDTO,
)
from src.models.user_model import User, UserRole
from src.dependencies.auth import get_authenticated_user_by_jwt, require_role
from src.exceptions import (
    PermissionDeniedException,
    UserNotFoundException,
    ShelterNotFoundException,
)

router = APIRouter(prefix="/users", tags=["Users"])
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# Update personal profile (self)
# ------------------------------
@router.patch("/self", response_model=UpdateProfileResponseDTO)
async def update_self(
    data: UpdateProfileRequestDTO,
    current_user: User = Depends(get_authenticated_user_by_jwt),
    service: UserService = Depends(get_user_service),
):
    try:
        return await service.update_profile(UUID(current_user.id), data)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))


# ------------------------------
# Block Or Unblock a specific User
# ------------------------------
@router.patch("/{user_id}/block", response_model=BlockUserResponseDTO)
async def block_user(
    user_id: UUID,
    data: BlockUserRequestDTO,
    current_user: User = Depends(_require_manager),
    service: UserService = Depends(get_user_service),
):
    try:
        return await service.set_block_status(user_id, UUID(current_user.id), data)
    except ShelterNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    except (UserNotFoundException, PermissionDeniedException):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")


# ------------------------------
# Record No Show for a Citizen (Manager only)
# ------------------------------
@router.patch("/{user_id}/no-show", response_model=RecordNoShowResponseDTO)
async def record_no_show(
    user_id: UUID,
    current_user: User = Depends(_require_manager),
    service: UserService = Depends(get_user_service),
):
    try:
        return await service.record_no_show(user_id, UUID(current_user.id))
    except ShelterNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    except (UserNotFoundException, PermissionDeniedException):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
