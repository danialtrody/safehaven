import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from src.services.need_service import NeedService
from src.models.need_model import Need, NeedPriority
from src.models.user_model import User, UserRole
from src.models.shelter_model import Shelter, ShelterStatus
from src.models.category_model import Category
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO


pytestmark = pytest.mark.asyncio

# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_need_repo():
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
def mock_shelter_repo():
    return AsyncMock()


@pytest.fixture
def mock_category_repo():
    return AsyncMock()


@pytest.fixture
def need_service(mock_need_repo, mock_user_repo, mock_shelter_repo, mock_category_repo):
    return NeedService(
        repo=mock_need_repo,
        user_repo=mock_user_repo,
        shelter_repo=mock_shelter_repo,
        category_repo=mock_category_repo,
    )


# ------------------------------
# Valid DTO
# ------------------------------
valid_need_dto = CreateNeedRequestDTO(
    title="Water bottles",
    description="Bottled water for shelter residents",
    category_id=uuid4(),
    quantity_needed=50,
    current_quantity=0,
    priority="NORMAL",
)


# ------------------------------
# Tests
# ------------------------------
async def test_create_need_success(
    need_service, mock_need_repo, mock_user_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_category_repo.get_by_id.return_value = Category(
        id=str(valid_need_dto.category_id),
        name="FOOD",
    )
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Shelter",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=20,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=True,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(manager_id),
    )
    created_need = Need(
        id=str(uuid4()),
        title=valid_need_dto.title,
        description=valid_need_dto.description,
        category_id=str(valid_need_dto.category_id),
        quantity_needed=valid_need_dto.quantity_needed,
        quantity_pledged=0,
        current_quantity=valid_need_dto.current_quantity,
        priority=NeedPriority.NORMAL,
        shelter_id=str(shelter_id),
    )
    mock_need_repo.create.return_value = created_need
    need_service.repo = mock_need_repo
    need_service.user_repo = mock_user_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    response = await need_service.create_need(shelter_id, manager_id, valid_need_dto)

    assert isinstance(response, NeedResponseDTO)
    assert response.title == valid_need_dto.title
    assert response.category_id == valid_need_dto.category_id


async def test_create_need_not_manager(need_service, mock_user_repo, mock_shelter_repo, mock_category_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_user_repo.get_by_id.return_value = User(
        id=manager_id,
        full_name="Citizen",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.CITIZEN,
        no_show_count=0,
    )
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Shelter",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=20,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=True,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(uuid4()),
    )
    need_service.user_repo = mock_user_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert "managers" in str(exc.value)


async def test_create_need_shelter_not_found(need_service, mock_user_repo, mock_shelter_repo, mock_category_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = None
    need_service.user_repo = mock_user_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert "Shelter not found" in str(exc.value)


async def test_create_need_shelter_not_owned_by_manager(
    need_service, mock_need_repo, mock_user_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Shelter",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=20,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=True,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(uuid4()),
    )
    need_service.repo = mock_need_repo
    need_service.user_repo = mock_user_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert "only add needs to shelters you manage" in str(exc.value).lower()


async def test_create_need_category_not_found(
    need_service, mock_need_repo, mock_user_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Shelter",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=20,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=True,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(manager_id),
    )
    mock_category_repo.get_by_id.return_value = None
    need_service.repo = mock_need_repo
    need_service.user_repo = mock_user_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert "Category not found" in str(exc.value)


async def test_create_need_invalid_priority():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        CreateNeedRequestDTO(
            title="Water bottles",
            description="Bottled water for shelter residents",
            category_id=uuid4(),
            quantity_needed=50,
            current_quantity=0,
            priority="X",
        )
