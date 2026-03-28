from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock
from uuid import uuid4

import pytest

from src.services.need_service import NeedService
from src.exceptions import ShelterNotFoundException
from src.models.need_model import NeedPriority
from src.models.user_model import UserRole
from src.dto.need_dto import CreateNeedRequestDTO, NeedsListResponseDTO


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
async def test_get_shelter_needs_success(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    n1 = SimpleNamespace(
        id=str(uuid4()), title="Water", description="Desc",
        category_id=str(uuid4()), quantity_needed=10,
        quantity_pledged=0, current_quantity=0, priority="NORMAL",
    )
    mock_need_repo.get_shelter_needs.return_value = ([n1], 1)
    mock_need_repo.get_shelter_need_categories.return_value = [
        SimpleNamespace(id=n1.category_id, name="WATER")
    ]

    response = await need_service.get_shelter_needs(shelter_id)

    assert isinstance(response, NeedsListResponseDTO)
    assert len(response.needs) == 1
    assert response.needs[0].title == "Water"
    assert response.total == 1
    assert response.categories[0].name == "WATER"
    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY, shelter_id, category_ids=None, priority=None,
        page=1, limit=20, only_not_full=True,
    )


async def test_get_shelter_needs_empty(need_service, mock_need_repo, mock_shelter_repo):
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []

    response = await need_service.get_shelter_needs(uuid4())

    assert response.needs == []
    assert response.total == 0
    assert response.categories == []


async def test_get_shelter_needs_with_filters(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    cat_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []

    response = await need_service.get_shelter_needs(
        shelter_id, category_ids=[cat_id], priority=NeedPriority.HIGH, page=2, limit=10,
    )

    assert response.page == 2
    assert response.limit == 10
    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY, shelter_id, category_ids=[cat_id], priority=NeedPriority.HIGH,
        page=2, limit=10, only_not_full=True,
    )


async def test_get_shelter_needs_multiple_categories(need_service, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    cat_a, cat_b = uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace()
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []

    await need_service.get_shelter_needs(shelter_id, category_ids=[cat_a, cat_b])

    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY, shelter_id, category_ids=[cat_a, cat_b], priority=None,
        page=1, limit=20, only_not_full=True,
    )


async def test_get_shelter_needs_as_shelter_manager_returns_all(
    need_service, mock_need_repo, mock_shelter_repo
):
    shelter_id, manager_id = uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_shelter_needs.return_value = ([], 0)
    mock_need_repo.get_shelter_need_categories.return_value = []

    await need_service.get_shelter_needs(
        shelter_id, current_user_id=manager_id, current_user_role=UserRole.MANAGER,
    )

    mock_need_repo.get_shelter_needs.assert_awaited_once_with(
        ANY, shelter_id, category_ids=None, priority=None,
        page=1, limit=20, only_not_full=False,
    )
    mock_need_repo.get_shelter_need_categories.assert_awaited_once_with(
        ANY, shelter_id, only_not_full=False,
    )


async def test_get_shelter_needs_shelter_not_found(need_service, mock_shelter_repo):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await need_service.get_shelter_needs(uuid4())
