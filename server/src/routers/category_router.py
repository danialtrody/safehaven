from fastapi import APIRouter, Depends, status

from src.services.category_service import CategoryService, get_category_service
from src.dto.category_dto import (
    CreateCategoryRequestDTO,
    CategoryResponseDTO,
    CategoriesListResponseDTO,
)
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dependencies.pagination import PaginationDep
from src.dependencies.roles import require_manager
from src.models.user_model import User

router = APIRouter(prefix="/categories", tags=["Categories"])


# ------------------------------
# GET /categories — authenticated users
# ------------------------------
@router.get("", response_model=CategoriesListResponseDTO)
async def get_categories(
    pagination: PaginationDep,
    _: User = Depends(get_authenticated_user_by_jwt),
    service: CategoryService = Depends(get_category_service),
):
    return await service.get_categories(page=pagination.page, limit=pagination.limit)


# ------------------------------
# POST /categories — MANAGER only
# ------------------------------
@router.post("", response_model=CategoryResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CreateCategoryRequestDTO,
    _: User = Depends(require_manager),
    service: CategoryService = Depends(get_category_service),
):
    return await service.create_category(data)
