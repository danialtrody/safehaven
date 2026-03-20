from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from src.services.category_service import CategoryService, get_category_service
from src.dto.category_dto import CreateCategoryRequestDTO, CategoryResponseDTO
from src.dependencies.auth import get_current_user
from src.exceptions import PermissionDeniedException, CategoryAlreadyExistsException

router = APIRouter(prefix="/categories", tags=["Categories"])


# ------------------------------
# POST /categories — MANAGER only
# ------------------------------
@router.post("", response_model=CategoryResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CreateCategoryRequestDTO,
    current_user_id: UUID = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
):
    try:
        return await service.create_category(data, current_user_id)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    except CategoryAlreadyExistsException as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
