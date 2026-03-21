import pytest
from unittest.mock import AsyncMock
from types import SimpleNamespace
from uuid import uuid4

from src.services.category_service import CategoryService
from src.dto.category_dto import CreateCategoryRequestDTO, CategoryResponseDTO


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
