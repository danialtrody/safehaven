from fastapi import APIRouter, Depends, HTTPException, status, Body
from uuid import UUID

from src.services.user_service import get_user_service, UserService
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
)
from src.models.user_model import UserRole, User
from src.dependencies.auth import get_current_user, require_role
from src.exceptions import (
    UserNotFoundException,
    PermissionDeniedException,
    UserAlreadyExistsException,
)

router = APIRouter(prefix="/users", tags=["Users"])


# ------------------------------
# Update personal profile (self)
# ------------------------------
@router.patch("/self", response_model=UpdateProfileResponseDTO)
async def update_self(
    data: UpdateProfileRequestDTO = Body(...),
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    try:
        return await service.update_profile(current_user.id, data)
    except UserNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except UserAlreadyExistsException as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))


# ------------------------------
# Block Or Unblock a specific User
# ------------------------------
@router.patch("/{user_id}/block", response_model=BlockUserResponseDTO)
async def block_user(
    user_id: UUID,
    data: BlockUserRequestDTO = Body(...),
    _: None = Depends(require_role(UserRole.MANAGER)),
    service: UserService = Depends(get_user_service),
):

    try:
        return await service.set_block_status(user_id, data)
    except UserNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
