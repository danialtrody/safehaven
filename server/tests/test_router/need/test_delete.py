import uuid

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.exceptions import (
    NeedHasPledgesException,
    NeedNotFoundException,
    PermissionDeniedException,
    ShelterNotFoundException,
)
from src.models.user_model import User, UserRole
from src.routers.need_router import _require_manager
from src.services.need_service import get_need_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()

_mock_manager = User(
    id=str(_user_id), full_name="Manager", phone_number="+1234567890",
    password_hash="hash", role=UserRole.MANAGER,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client_manager(mock_service):
    app.dependency_overrides[get_need_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    app.dependency_overrides[get_need_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# DELETE /shelters/{shelter_id}/needs/{need_id}
# ------------------------------
def test_delete_need_success_returns_204(client_manager, mock_service):
    mock_service.delete_need.return_value = None

    response = client_manager.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")

    assert response.status_code == 204
    assert response.content == b""
    mock_service.delete_need.assert_awaited_once_with(_shelter_id, _need_id, _user_id)


def test_delete_need_has_pledges_returns_409(client_manager, mock_service):
    mock_service.delete_need.side_effect = NeedHasPledgesException("Cannot delete.")
    response = client_manager.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")
    assert response.status_code == 409


def test_delete_need_not_found_returns_404(client_manager, mock_service):
    mock_service.delete_need.side_effect = NeedNotFoundException("Not found.")
    response = client_manager.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")
    assert response.status_code == 404


def test_delete_need_permission_denied_returns_403(client_manager, mock_service):
    mock_service.delete_need.side_effect = PermissionDeniedException("Not your shelter.")
    response = client_manager.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")
    assert response.status_code == 403


def test_delete_need_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.delete_need.side_effect = ShelterNotFoundException("Shelter not found.")
    response = client_manager.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")
    assert response.status_code == 404


def test_delete_need_no_auth_returns_401(client_no_auth):
    response = client_no_auth.delete(f"/shelters/{_shelter_id}/needs/{_need_id}")
    assert response.status_code == 401
