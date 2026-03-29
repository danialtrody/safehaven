from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock
from uuid import uuid4

import pytest

from src.services.need_service import NeedService
from src.exceptions import (
    CategoryNotFoundException,
    NeedAlreadyExistsException,
    NeedNotFoundException,
    ShelterNotFoundException,
)
from src.models.category_model import Category
from src.models.need_model import NeedPriority
from src.dto.need_dto import NeedResponseDTO, UpdateNeedRequestDTO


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
# Tests
# ------------------------------
async def test_update_need_success(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id, new_category_id = uuid4(), uuid4(), uuid4(), uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated water", category_id=new_category_id, quantity_needed=60,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.get_by_title_in_shelter.return_value = None
    mock_category_repo.get_by_id.return_value = Category(id=str(new_category_id), name="WATER")
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), title="Updated water",
        description="Bottled water for shelter residents",
        category_id=str(new_category_id), quantity_needed=60,
        quantity_pledged=0, current_quantity=0, priority="NORMAL",
        shelter_id=str(shelter_id),
    )

    response = await need_service.update_need(shelter_id, need_id, manager_id, update_dto)

    assert isinstance(response, NeedResponseDTO)
    assert response.title == "Updated water"
    assert response.quantity_needed == 60
    mock_need_repo.update.assert_awaited_once_with(
        ANY, need_id,
        {"title": "Updated water", "category_id": str(new_category_id), "quantity_needed": 60},
    )


async def test_update_need_not_found(need_service, mock_need_repo, mock_shelter_repo):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = None

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="updated"),
        )


async def test_update_need_category_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id, bad_category_id = uuid4(), uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_category_repo.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(category_id=bad_category_id),
        )


async def test_update_need_all_allowed_fields(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id, category_id = uuid4(), uuid4(), uuid4(), uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated title", description="Updated description",
        category_id=category_id, quantity_needed=120,
        current_quantity=30, priority=NeedPriority.CRITICAL,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.get_by_title_in_shelter.return_value = None
    mock_category_repo.get_by_id.return_value = Category(id=str(category_id), name="MEDICAL")
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), title="Updated title", description="Updated description",
        category_id=str(category_id), quantity_needed=120, quantity_pledged=10,
        current_quantity=30, priority="CRITICAL", shelter_id=str(shelter_id),
    )

    response = await need_service.update_need(shelter_id, need_id, manager_id, update_dto)

    assert response.title == "Updated title"
    assert response.priority == NeedPriority.CRITICAL
    mock_need_repo.update.assert_awaited_once_with(
        ANY, need_id,
        {
            "title": "Updated title", "description": "Updated description",
            "category_id": str(category_id), "quantity_needed": 120,
            "current_quantity": 30, "priority": NeedPriority.CRITICAL,
        },
    )


async def test_update_need_duplicate_title(
    need_service, mock_need_repo, mock_shelter_repo
):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.get_by_title_in_shelter.return_value = SimpleNamespace(id=str(uuid4()))  # different need, same title

    with pytest.raises(NeedAlreadyExistsException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="Duplicate title"),
        )


async def test_update_need_race_delete_returns_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.get_by_title_in_shelter.return_value = None
    mock_need_repo.update.return_value = None  # row deleted mid-flight

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="Updated title"),
        )
