from fastapi import APIRouter, Depends, HTTPException, status

from src.services.category_service import CategoryService, get_category_service
from src.dto.category_dto import CreateCategoryRequestDTO, CategoryResponseDTO
from src.dependencies.auth import require_role
from src.models.user_model import User, UserRole
from src.exceptions import CategoryAlreadyExistsException

router = APIRouter(prefix="/categories", tags=["Categories"])
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# POST /categories — MANAGER only
# ------------------------------
@router.post("", response_model=CategoryResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CreateCategoryRequestDTO,
    _: User = Depends(_require_manager),
    service: CategoryService = Depends(get_category_service),
):
    try:
        return await service.create_category(data)
    except CategoryAlreadyExistsException as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
