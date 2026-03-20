import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from src.services.category_service import CategoryService
from src.models.category_model import Category
from src.models.user_model import User, UserRole
from src.dto.category_dto import CreateCategoryRequestDTO, CategoryResponseDTO


pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_category_repo():
    return AsyncMock()


@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.get_by_id.return_value = User(
        id=uuid4(),
        full_name="Manager",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.MANAGER,
        no_show_count=0,
    )
    return repo


@pytest.fixture
def category_service(mock_category_repo, mock_user_repo):
    return CategoryService(repo=mock_category_repo, user_repo=mock_user_repo)


# ------------------------------
# Valid DTO
# ------------------------------
valid_category_dto = CreateCategoryRequestDTO(name="FOOD")


# ------------------------------
# Tests
# ------------------------------
async def test_create_category_success(category_service, mock_category_repo, mock_user_repo):
    manager_id = uuid4()
    mock_category_repo.get_by_name.return_value = None
    created_category = Category(id=str(uuid4()), name=valid_category_dto.name)
    mock_category_repo.create.return_value = created_category
    category_service.repo = mock_category_repo
    category_service.user_repo = mock_user_repo

    response = await category_service.create_category(valid_category_dto, manager_id)

    assert isinstance(response, CategoryResponseDTO)
    assert response.name == valid_category_dto.name


async def test_create_category_not_manager(category_service, mock_category_repo, mock_user_repo):
    manager_id = uuid4()
    mock_user_repo.get_by_id.return_value = User(
        id=manager_id,
        full_name="Citizen",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.CITIZEN,
        no_show_count=0,
    )
    category_service.repo = mock_category_repo
    category_service.user_repo = mock_user_repo

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException) as exc:
        await category_service.create_category(valid_category_dto, manager_id)
    assert "managers" in str(exc.value)


async def test_create_category_already_exists(category_service, mock_category_repo, mock_user_repo):
    manager_id = uuid4()
    mock_category_repo.get_by_name.return_value = Category(
        id=str(uuid4()),
        name=valid_category_dto.name,
    )
    category_service.repo = mock_category_repo
    category_service.user_repo = mock_user_repo

    from src.exceptions import CategoryAlreadyExistsException

    with pytest.raises(CategoryAlreadyExistsException) as exc:
        await category_service.create_category(valid_category_dto, manager_id)
    assert "already exists" in str(exc.value)
