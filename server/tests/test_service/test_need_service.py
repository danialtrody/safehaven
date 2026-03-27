from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from src.services.need_service import NeedService
from src.exceptions import (
    CategoryNotFoundException,
    NeedHasPledgesException,
    PermissionDeniedException,
    ShelterNotFoundException,
)
from src.models.category_model import Category
from src.models.shelter_model import Shelter, ShelterStatus
from src.models.need_model import NeedPriority
from src.models.user_model import UserRole
from src.dto.need_dto import (
    CreateNeedRequestDTO,
    UpdateNeedRequestDTO,
    NeedResponseDTO,
    NeedsListResponseDTO,
)



# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_need_repo():
    return AsyncMock()


@pytest.fixture
def mock_shelter_repo():
    return AsyncMock()


@pytest.fixture
def mock_category_repo():
    return AsyncMock()


@pytest.fixture
def need_service(mock_need_repo, mock_shelter_repo, mock_category_repo):
    return NeedService(
        repo=mock_need_repo,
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
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_category_repo.get_by_id.return_value = Category(
        id=str(valid_need_dto.category_id),
        name="FOOD",
    )
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Test Shelter",
        street="Test Street",
        city="Test City",
        zip_code="00000",
        latitude=0.0,
        longitude=0.0,
        max_capacity=100,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=False,
        contact_phone="0500000000",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(manager_id),
    )
    created_need = SimpleNamespace(
        id=str(uuid4()),
        title=valid_need_dto.title,
        description=valid_need_dto.description,
        category_id=str(valid_need_dto.category_id),
        quantity_needed=valid_need_dto.quantity_needed,
        quantity_pledged=0,
        current_quantity=valid_need_dto.current_quantity,
        priority="NORMAL",
        shelter_id=str(shelter_id),
    )
    mock_need_repo.create.return_value = created_need
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    response = await need_service.create_need(shelter_id, manager_id, valid_need_dto)

    assert isinstance(response, NeedResponseDTO)
    assert response.title == valid_need_dto.title
    assert response.category_id == valid_need_dto.category_id


async def test_create_need_shelter_not_found(need_service, mock_shelter_repo, mock_category_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = None
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    with pytest.raises(ShelterNotFoundException):
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)

async def test_create_need_shelter_not_owned_by_manager(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id),
        name="Test Shelter",
        street="Test Street",
        city="Test City",
        zip_code="00000",
        latitude=0.0,
        longitude=0.0,
        max_capacity=100,
        status=ShelterStatus.OPEN,
        is_wheelchair_accessible=False,
        contact_phone="0500000000",
        pet_friendly=False,
        opening_hours=None,
        manager_id=str(uuid4()),
    )
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    with pytest.raises(PermissionDeniedException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert isinstance(exc.value, PermissionDeniedException)


async def test_create_need_category_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        manager_id=str(manager_id),
    )
    mock_category_repo.get_by_id.return_value = None
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    with pytest.raises(CategoryNotFoundException) as exc:
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)
    assert isinstance(exc.value, CategoryNotFoundException)


async def test_get_shelter_needs_success(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    n1 = SimpleNamespace(
        id=str(uuid4()),
        title="Water",
        description="Desc",
        category_id=str(uuid4()),
        quantity_needed=10,
        quantity_pledged=0,
        current_quantity=0,
        priority="NORMAL",
    )
    mock_need_repo.get_shelter_needs.return_value = ([n1], 1)
    mock_need_repo.get_shelter_need_categories.return_value = [
        SimpleNamespace(id=n1.category_id, name="WATER")
    ]
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    response = await need_service.get_shelter_needs(shelter_id)

    assert isinstance(response, NeedsListResponseDTO)
    assert len(response.needs) == 1
    assert response.needs[0].title == "Water"
    assert response.page == 1
    assert response.limit == 20
    assert response.total == 1
    assert len(response.categories) == 1
    assert response.categories[0].name == "WATER"
    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY,
        shelter_id,
        category_ids=None,
        priority=None,
        page=1,
        limit=20,
        only_not_full=True,
    )
    mock_need_repo.get_shelter_need_categories.assert_awaited_once_with(
        ANY,
        shelter_id,
        only_not_full=True,
    )


async def test_get_shelter_needs_empty(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    response = await need_service.get_shelter_needs(shelter_id)

    assert isinstance(response, NeedsListResponseDTO)
    assert response.needs == []
    assert response.page == 1
    assert response.limit == 20
    assert response.total == 0
    assert response.categories == []


async def test_get_shelter_needs_with_filters(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    cat_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    response = await need_service.get_shelter_needs(
        shelter_id,
        category_ids=[cat_id],
        priority=NeedPriority.HIGH,
        page=2,
        limit=10,
    )

    assert response.page == 2
    assert response.limit == 10
    assert response.total == 0
    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY,
        shelter_id,
        category_ids=[cat_id],
        priority=NeedPriority.HIGH,
        page=2,
        limit=10,
        only_not_full=True,
    )
    mock_need_repo.get_shelter_need_categories.assert_awaited_once_with(
        ANY,
        shelter_id,
        only_not_full=True,
    )


async def test_get_shelter_needs_multiple_categories(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    cat_a = uuid4()
    cat_b = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    await need_service.get_shelter_needs(shelter_id, category_ids=[cat_a, cat_b])

    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY,
        shelter_id,
        category_ids=[cat_a, cat_b],
        priority=None,
        page=1,
        limit=20,
        only_not_full=True,
    )
    mock_need_repo.get_shelter_need_categories.assert_awaited_once_with(
        ANY,
        shelter_id,
        only_not_full=True,
    )


async def test_get_shelter_needs_as_shelter_manager_returns_all(
    need_service, mock_need_repo, mock_shelter_repo
):
    shelter_id = uuid4()
    manager_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    await need_service.get_shelter_needs(
        shelter_id,
        current_user_id=manager_id,
        current_user_role=UserRole.MANAGER,
    )

    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY,
        shelter_id,
        category_ids=None,
        priority=None,
        page=1,
        limit=20,
        only_not_full=False,
    )
    mock_need_repo.get_shelter_need_categories.assert_awaited_once_with(
        ANY,
        shelter_id,
        only_not_full=False,
    )


async def test_get_shelter_needs_shelter_not_found(need_service, mock_shelter_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = None
    need_service.shelter_repo = mock_shelter_repo

    with pytest.raises(ShelterNotFoundException) as exc:
        await need_service.get_shelter_needs(shelter_id)
    assert isinstance(exc.value, ShelterNotFoundException)


async def test_create_need_invalid_priority():
    with pytest.raises(ValidationError):
        CreateNeedRequestDTO(
            title="Water bottles",
            description="Bottled water for shelter residents",
            category_id=uuid4(),
            quantity_needed=50,
            current_quantity=0,
            priority="X",
        )


async def test_update_need_success(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    new_category_id = uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated water",
        category_id=new_category_id,
        quantity_needed=60,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
    )
    mock_category_repo.get_by_id.return_value = Category(
        id=str(new_category_id),
        name="WATER",
    )
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id),
        title="Updated water",
        description="Bottled water for shelter residents",
        category_id=str(new_category_id),
        quantity_needed=60,
        quantity_pledged=0,
        current_quantity=0,
        priority="NORMAL",
        shelter_id=str(shelter_id),
    )
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    response = await need_service.update_need(shelter_id, need_id, manager_id, update_dto)

    assert isinstance(response, NeedResponseDTO)
    assert response.title == "Updated water"
    assert response.quantity_needed == 60
    mock_need_repo.update.assert_awaited_once_with(
        ANY,
        need_id,
        {
            "title": "Updated water",
            "category_id": str(new_category_id),
            "quantity_needed": 60,
        },
    )


async def test_update_need_not_found(need_service, mock_need_repo, mock_shelter_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = None
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    from src.exceptions import NeedNotFoundException

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id,
            need_id,
            manager_id,
            UpdateNeedRequestDTO(title="updated"),
        )


async def test_update_need_category_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    bad_category_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
    )
    mock_category_repo.get_by_id.return_value = None
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import CategoryNotFoundException

    with pytest.raises(CategoryNotFoundException):
        await need_service.update_need(
            shelter_id,
            need_id,
            manager_id,
            UpdateNeedRequestDTO(category_id=bad_category_id),
        )


async def test_update_need_all_allowed_fields(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    category_id = uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated title",
        description="Updated description",
        category_id=category_id,
        quantity_needed=120,
        current_quantity=30,
        priority=NeedPriority.CRITICAL,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
    )
    mock_category_repo.get_by_id.return_value = Category(
        id=str(category_id),
        name="MEDICAL",
    )
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id),
        title="Updated title",
        description="Updated description",
        category_id=str(category_id),
        quantity_needed=120,
        quantity_pledged=10,
        current_quantity=30,
        priority="CRITICAL",
        shelter_id=str(shelter_id),
    )
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    response = await need_service.update_need(shelter_id, need_id, manager_id, update_dto)

    assert response.title == "Updated title"
    assert response.description == "Updated description"
    assert response.category_id == category_id
    assert response.quantity_needed == 120
    assert response.current_quantity == 30
    assert response.priority == NeedPriority.CRITICAL
    mock_need_repo.update.assert_awaited_once_with(
        ANY,
        need_id,
        {
            "title": "Updated title",
            "description": "Updated description",
            "category_id": str(category_id),
            "quantity_needed": 120,
            "current_quantity": 30,
            "priority": NeedPriority.CRITICAL,
        },
    )


async def test_update_need_race_delete_returns_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
    )
    mock_need_repo.update.return_value = None
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo
    need_service.category_repo = mock_category_repo

    from src.exceptions import NeedNotFoundException

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id,
            need_id,
            manager_id,
            UpdateNeedRequestDTO(title="Updated title"),
        )


async def test_delete_need_success(need_service, mock_need_repo, mock_shelter_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "deleted"
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    await need_service.delete_need(shelter_id, need_id, manager_id)

    mock_need_repo.delete_need_if_no_pledges.assert_awaited_once_with(ANY, shelter_id, need_id)


async def test_delete_need_has_pledges(need_service, mock_need_repo, mock_shelter_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "has_pledges"
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    with pytest.raises(NeedHasPledgesException):
        await need_service.delete_need(shelter_id, need_id, manager_id)


async def test_delete_need_not_found(need_service, mock_need_repo, mock_shelter_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "not_found"
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    from src.exceptions import NeedNotFoundException

    with pytest.raises(NeedNotFoundException):
        await need_service.delete_need(shelter_id, need_id, manager_id)


async def test_delete_need_permission_denied(need_service, mock_need_repo, mock_shelter_repo):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(uuid4()))
    need_service.repo = mock_need_repo
    need_service.shelter_repo = mock_shelter_repo

    with pytest.raises(PermissionDeniedException):
        await need_service.delete_need(shelter_id, need_id, manager_id)

    mock_need_repo.delete_need_if_no_pledges.assert_not_awaited()