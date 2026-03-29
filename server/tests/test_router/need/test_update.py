import uuid

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dto.need_dto import NeedResponseDTO
from src.exceptions import (
    CategoryNotFoundException,
    NeedAlreadyExistsException,
    NeedNotFoundException,
    PermissionDeniedException,
    ShelterNotFoundException,
)
from src.models.user_model import User, UserRole
from src.dependencies.roles import require_manager
from src.services.need_service import get_need_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()

_need_response = NeedResponseDTO(
    id=_need_id, title="Water bottles",
    description="Bottled water for shelter residents",
    category_id=uuid.uuid4(), quantity_needed=50,
    quantity_pledged=0, current_quantity=0, priority="NORMAL",
)

_update_need_payload = {"title": "Updated water bottles", "quantity_needed": 75}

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
    app.dependency_overrides[require_manager] = lambda: _mock_manager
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
# PATCH /shelters/{shelter_id}/needs/{need_id}
# ------------------------------
def test_update_need_success(client_manager, mock_service):
    updated = _need_response.model_copy(
        update={"title": "Updated water bottles", "quantity_needed": 75}
    )
    mock_service.update_need.return_value = updated

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated water bottles"
    assert response.json()["quantity_needed"] == 75
    mock_service.update_need.assert_awaited_once()


def test_update_need_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = NeedNotFoundException("Need with id not found.")
    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_need_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = ShelterNotFoundException("Shelter not found.")
    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 404


def test_update_need_category_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = CategoryNotFoundException("Category not found.")
    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 404


def test_update_need_permission_denied_returns_403(client_manager, mock_service):
    mock_service.update_need.side_effect = PermissionDeniedException(
        "You can only update needs in shelters you manage."
    )
    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 403
    assert "shelters you manage" in response.json()["detail"]


def test_update_need_duplicate_title_returns_409(client_manager, mock_service):
    mock_service.update_need.side_effect = NeedAlreadyExistsException(
        "A need with the title 'Updated water bottles' already exists in this shelter."
    )
    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 409


def test_update_need_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload,
    )
    assert response.status_code == 401
