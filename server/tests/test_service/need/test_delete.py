from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock
from uuid import uuid4

import pytest

from src.services.need_service import NeedService
from src.exceptions import (
    NeedHasPledgesException,
    NeedNotFoundException,
    PermissionDeniedException,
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
def need_service(mock_need_repo, mock_shelter_repo):
    return NeedService(
        repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
        category_repo=AsyncMock(),
    )


# ------------------------------
# Tests
# ------------------------------
async def test_delete_need_success(need_service, mock_need_repo, mock_shelter_repo):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "deleted"

    await need_service.delete_need(shelter_id, need_id, manager_id)

    mock_need_repo.delete_need_if_no_pledges.assert_awaited_once_with(ANY, shelter_id, need_id)


async def test_delete_need_has_pledges(need_service, mock_need_repo, mock_shelter_repo):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "has_pledges"

    with pytest.raises(NeedHasPledgesException):
        await need_service.delete_need(shelter_id, need_id, manager_id)


async def test_delete_need_not_found(need_service, mock_need_repo, mock_shelter_repo):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.delete_need_if_no_pledges.return_value = "not_found"

    with pytest.raises(NeedNotFoundException):
        await need_service.delete_need(shelter_id, need_id, manager_id)


async def test_delete_need_permission_denied(need_service, mock_need_repo, mock_shelter_repo):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(uuid4()))

    with pytest.raises(PermissionDeniedException):
        await need_service.delete_need(shelter_id, need_id, manager_id)

    mock_need_repo.delete_need_if_no_pledges.assert_not_awaited()
