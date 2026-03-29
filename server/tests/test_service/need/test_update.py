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
from src.models.pledge_model import PledgeStatus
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
def mock_pledge_repo():
    return AsyncMock()


@pytest.fixture
def mock_user_repo():
    return AsyncMock()


@pytest.fixture
def mock_notification_service():
    return AsyncMock()


@pytest.fixture
def need_service(
    mock_need_repo, mock_shelter_repo, mock_category_repo,
    mock_pledge_repo, mock_user_repo, mock_notification_service,
):
    return NeedService(
        repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
        category_repo=mock_category_repo,
        pledge_repo=mock_pledge_repo,
        user_repo=mock_user_repo,
        notification_service=mock_notification_service,
    )


# ------------------------------
# Tests
# ------------------------------
async def test_update_need_success(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo, mock_pledge_repo
):
    manager_id, shelter_id, need_id, new_category_id = uuid4(), uuid4(), uuid4(), uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated water", category_id=new_category_id, quantity_needed=60,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.title_exists_in_shelter.return_value = False
    mock_category_repo.get_by_id.return_value = Category(id=str(new_category_id), name="WATER")
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), title="Updated water",
        description="Bottled water for shelter residents",
        category_id=str(new_category_id), quantity_needed=60,
        quantity_pledged=0, current_quantity=0, priority="NORMAL",
        shelter_id=str(shelter_id),
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = None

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
    mock_need_repo.get_by_id_for_update.return_value = None

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="updated"),
        )


async def test_update_need_category_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id, bad_category_id = uuid4(), uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_category_repo.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(category_id=bad_category_id),
        )


async def test_update_need_all_allowed_fields(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo, mock_pledge_repo
):
    manager_id, shelter_id, need_id, category_id = uuid4(), uuid4(), uuid4(), uuid4()
    update_dto = UpdateNeedRequestDTO(
        title="Updated title", description="Updated description",
        category_id=category_id, quantity_needed=120,
        current_quantity=30, priority=NeedPriority.CRITICAL,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.title_exists_in_shelter.return_value = False
    mock_category_repo.get_by_id.return_value = Category(id=str(category_id), name="MEDICAL")
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), title="Updated title", description="Updated description",
        category_id=str(category_id), quantity_needed=120, quantity_pledged=10,
        current_quantity=30, priority="CRITICAL", shelter_id=str(shelter_id),
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = None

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
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.title_exists_in_shelter.return_value = True

    with pytest.raises(NeedAlreadyExistsException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="Duplicate title"),
        )


async def test_update_need_race_delete_returns_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.title_exists_in_shelter.return_value = False
    mock_need_repo.update.return_value = None  # row deleted mid-flight

    with pytest.raises(NeedNotFoundException):
        await need_service.update_need(
            shelter_id, need_id, manager_id, UpdateNeedRequestDTO(title="Updated title"),
        )


# ------------------------------
# Auto-approve pending pledge tests
# ------------------------------

async def test_update_quantity_needed_auto_approves_pending_pledge(
    need_service, mock_need_repo, mock_shelter_repo, mock_pledge_repo,
    mock_user_repo, mock_notification_service,
):
    """When quantity_needed increases and a pending pledge now fits, it is auto-approved
    and citizen + manager receive the same notifications as a manual approval."""
    manager_id, shelter_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    citizen_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        manager_id=str(manager_id), name="Shelter A",
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    # after main update: remaining = 15 - 0 - 10 = 5, pending.quantity = 5 → fits
    updated_need = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=15, quantity_pledged=10, current_quantity=0,
        priority="NORMAL",
    )
    refreshed_need = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=15, quantity_pledged=15, current_quantity=0,
        priority="NORMAL",
    )
    mock_need_repo.update.side_effect = [updated_need, refreshed_need]
    mock_pledge_repo.get_pending_pledge_for_need.return_value = SimpleNamespace(
        id=str(pledge_id), quantity=5, citizen_id=str(citizen_id),
    )
    mock_user_repo.get_by_id.side_effect = [
        SimpleNamespace(phone_number="+1111111111", full_name="Jane Doe"),  # citizen
        SimpleNamespace(phone_number="+2222222222", full_name="Manager Bob"),  # manager
    ]

    response = await need_service.update_need(
        shelter_id, need_id, manager_id, UpdateNeedRequestDTO(quantity_needed=15)
    )

    mock_pledge_repo.set_status.assert_awaited_once_with(ANY, pledge_id, PledgeStatus.ACTIVE)
    assert mock_need_repo.update.await_count == 2
    assert response.quantity_pledged == 15
    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_update_quantity_needed_no_pending_pledge_skips_auto_approve(
    need_service, mock_need_repo, mock_shelter_repo, mock_pledge_repo, mock_notification_service,
):
    """When no pending pledge exists, no auto-approve or notifications occur."""
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id), name="Shelter A")
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=15, quantity_pledged=10, current_quantity=0,
        priority="NORMAL",
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = None

    await need_service.update_need(
        shelter_id, need_id, manager_id, UpdateNeedRequestDTO(quantity_needed=15)
    )

    mock_pledge_repo.set_status.assert_not_awaited()
    mock_need_repo.update.assert_awaited_once()
    mock_notification_service.send_whatsapp_message.assert_not_awaited()


async def test_update_quantity_needed_partial_fit_approves_partial(
    need_service, mock_need_repo, mock_shelter_repo, mock_pledge_repo,
    mock_user_repo, mock_notification_service,
):
    """When 0 < remaining < pending.quantity, a new ACTIVE pledge is created for `remaining`
    and the PENDING pledge quantity is reduced by that amount."""
    manager_id, shelter_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    citizen_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        manager_id=str(manager_id), name="Shelter A",
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    # remaining = 105 - 0 - 100 = 5, pending.quantity = 10 → partial: ACTIVE(5) + PENDING(5)
    updated_need = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=105, quantity_pledged=100, current_quantity=0,
        priority="NORMAL",
    )
    refreshed_need = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=105, quantity_pledged=105, current_quantity=0,
        priority="NORMAL",
    )
    mock_need_repo.update.side_effect = [updated_need, refreshed_need]
    mock_pledge_repo.get_pending_pledge_for_need.return_value = SimpleNamespace(
        id=str(pledge_id), quantity=10, citizen_id=str(citizen_id),
        need_id=str(need_id), shelter_id=str(shelter_id), deadline=None,
    )
    mock_user_repo.get_by_id.side_effect = [
        SimpleNamespace(phone_number="+1111111111", full_name="Jane Doe"),
        SimpleNamespace(phone_number="+2222222222", full_name="Manager Bob"),
    ]

    response = await need_service.update_need(
        shelter_id, need_id, manager_id, UpdateNeedRequestDTO(quantity_needed=105)
    )

    # PENDING reduced, new ACTIVE created (no set_status call)
    mock_pledge_repo.set_status.assert_not_awaited()
    mock_pledge_repo.update.assert_awaited_once_with(ANY, pledge_id, {"quantity": 5})
    mock_pledge_repo.create.assert_awaited_once()
    assert mock_need_repo.update.await_count == 2
    assert response.quantity_pledged == 105
    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_update_quantity_needed_no_remaining_keeps_pending(
    need_service, mock_need_repo, mock_shelter_repo, mock_pledge_repo, mock_notification_service,
):
    """When remaining <= 0, the PENDING pledge is untouched."""
    manager_id, shelter_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id), name="Shelter A")
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
    )
    # remaining = 100 - 0 - 100 = 0 → no action
    mock_need_repo.update.return_value = SimpleNamespace(
        id=str(need_id), shelter_id=str(shelter_id),
        title="Water", description="desc", category_id=str(uuid4()),
        quantity_needed=100, quantity_pledged=100, current_quantity=0,
        priority="NORMAL",
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = SimpleNamespace(
        id=str(pledge_id), quantity=10, citizen_id=str(uuid4()),
    )

    await need_service.update_need(
        shelter_id, need_id, manager_id, UpdateNeedRequestDTO(quantity_needed=100)
    )

    mock_pledge_repo.set_status.assert_not_awaited()
    mock_pledge_repo.update.assert_not_awaited()
    mock_pledge_repo.create.assert_not_awaited()
    mock_notification_service.send_whatsapp_message.assert_not_awaited()
