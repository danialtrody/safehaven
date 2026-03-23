from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.services.category_service import CategoryService, get_category_service
from src.dto.category_dto import (
    CreateCategoryRequestDTO,
    CategoryResponseDTO,
    CategoriesListResponseDTO,
)
from src.dependencies.auth import require_role, extract_user_id_from_jwt
from src.models.user_model import User, UserRole
from src.exceptions import CategoryAlreadyExistsException

router = APIRouter(prefix="/categories", tags=["Categories"])
_require_manager = require_role(UserRole.MANAGER)


# ------------------------------
# GET /categories — authenticated users
# ------------------------------
@router.get("", response_model=CategoriesListResponseDTO)
async def get_categories(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _: UUID = Depends(extract_user_id_from_jwt),
    service: CategoryService = Depends(get_category_service),
):
    return await service.get_categories(page=page, limit=limit)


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
