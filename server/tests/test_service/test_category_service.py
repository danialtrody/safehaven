import pytest
from unittest.mock import ANY, AsyncMock
from types import SimpleNamespace
from uuid import uuid4

from src.services.category_service import CategoryService
from src.dto.category_dto import (
    CreateCategoryRequestDTO,
    CategoryResponseDTO,
    CategoriesListResponseDTO,
)


pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_category_repo():
    return AsyncMock()


@pytest.fixture
def category_service(mock_category_repo):
    return CategoryService(repo=mock_category_repo)


# ------------------------------
# Valid DTO
# ------------------------------
valid_category_dto = CreateCategoryRequestDTO(name="FOOD")


# ------------------------------
# Tests
# ------------------------------
async def test_create_category_success(category_service, mock_category_repo):
    mock_category_repo.get_by_name.return_value = None
    created_category = SimpleNamespace(id=str(uuid4()), name=valid_category_dto.name)
    mock_category_repo.create.return_value = created_category
    category_service.repo = mock_category_repo

    response = await category_service.create_category(valid_category_dto)

    assert isinstance(response, CategoryResponseDTO)
    assert response.name == valid_category_dto.name


async def test_create_category_already_exists(category_service, mock_category_repo):
    mock_category_repo.get_by_name.return_value = SimpleNamespace(
        id=str(uuid4()),
        name=valid_category_dto.name,
    )
    category_service.repo = mock_category_repo

    from src.exceptions import CategoryAlreadyExistsException

    with pytest.raises(CategoryAlreadyExistsException) as exc:
        await category_service.create_category(valid_category_dto)
    assert "already exists" in str(exc.value)


async def test_get_categories_success(category_service, mock_category_repo):
    c1 = SimpleNamespace(id=str(uuid4()), name="FOOD")
    c2 = SimpleNamespace(id=str(uuid4()), name="MEDICAL")
    mock_category_repo.count_all_categories.return_value = 2
    mock_category_repo.get_all_categories.return_value = [c1, c2]
    category_service.repo = mock_category_repo

    response = await category_service.get_categories()

    assert isinstance(response, CategoriesListResponseDTO)
    assert len(response.categories) == 2
    assert response.categories[0].name == "FOOD"
    assert response.page == 1
    assert response.limit == 20
    assert response.total == 2
    mock_category_repo.count_all_categories.assert_awaited_once_with(ANY)


async def test_get_categories_empty(category_service, mock_category_repo):
    mock_category_repo.count_all_categories.return_value = 0
    mock_category_repo.get_all_categories.return_value = []
    category_service.repo = mock_category_repo

    response = await category_service.get_categories()

    assert response.categories == []
    assert response.page == 1
    assert response.limit == 20
    assert response.total == 0


async def test_get_categories_pagination(category_service, mock_category_repo):
    mock_category_repo.count_all_categories.return_value = 42
    mock_category_repo.get_all_categories.return_value = []
    category_service.repo = mock_category_repo

    response = await category_service.get_categories(page=3, limit=5)

    assert response.page == 3
    assert response.limit == 5
    assert response.total == 42
    mock_category_repo.count_all_categories.assert_awaited_once_with(ANY)
    mock_category_repo.get_all_categories.assert_awaited_once_with(
        ANY,
        page=3,
        limit=5,
    )
