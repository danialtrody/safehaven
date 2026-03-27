import pytest
import uuid
from fastapi.testclient import TestClient

from src.app import app
from src.services.need_service import get_need_service
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.routers.need_router import _require_manager
from src.models.user_model import User, UserRole
from src.dto.need_dto import NeedResponseDTO, NeedsListResponseDTO
from src.models.need_model import NeedPriority
from src.exceptions import (
    PermissionDeniedException,
    ShelterNotFoundException,
    NeedNotFoundException,
    NeedHasPledgesException,
    CategoryNotFoundException,
)

# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()

_need_payload = {
    "title": "Water bottles",
    "description": "Bottled water for shelter residents",
    "category_id": str(uuid.uuid4()),
    "quantity_needed": 50,
    "current_quantity": 0,
    "priority": "NORMAL",
}
_update_need_payload = {
    "title": "Updated water bottles",
    "quantity_needed": 75,
}

_need_response = NeedResponseDTO(
    id=_need_id,
    title="Water bottles",
    description="Bottled water for shelter residents",
    category_id=uuid.uuid4(),
    quantity_needed=50,
    quantity_pledged=0,
    current_quantity=0,
    priority="NORMAL",
)

_needs_list_response = NeedsListResponseDTO(
    needs=[_need_response],
    categories=[{"id": str(_need_response.category_id), "name": "WATER"}],
    page=1,
    limit=20,
    total=1,
)


_mock_manager = User(
    id=str(_user_id),
    full_name="Manager",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.MANAGER,
)

_mock_citizen = User(
    id=str(uuid.uuid4()),
    full_name="Citizen",
    phone_number="+1111111111",
    password_hash="hash",
    role=UserRole.CITIZEN,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client_auth(mock_service):
    """Authenticated client (any user) with mocked need service."""
    app.dependency_overrides[get_need_service] = lambda: mock_service
    app.dependency_overrides[get_authenticated_user_by_jwt] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_manager(mock_service):
    """Authenticated manager client with mocked need service."""
    app.dependency_overrides[get_need_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    """Client with no authentication."""
    app.dependency_overrides[get_need_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# GET /shelters/{shelter_id}/needs
# ------------------------------
def test_get_shelter_needs_success(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = _needs_list_response

    response = client_auth.get(f"/shelters/{_shelter_id}/needs")

    assert response.status_code == 200
    data = response.json()
    assert len(data["needs"]) == 1
    assert data["needs"][0]["title"] == "Water bottles"
    assert len(data["categories"]) == 1
    assert data["categories"][0]["name"] == "WATER"
    assert data["page"] == 1
    assert data["limit"] == 20
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id,
        category_ids=None,
        priority=None,
        page=1,
        limit=20,
        current_user_id=uuid.UUID(_mock_citizen.id),
        current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_with_filters(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = NeedsListResponseDTO(
        needs=[], categories=[], page=2, limit=10, total=0
    )
    cat_id = uuid.uuid4()
    response = client_auth.get(
        f"/shelters/{_shelter_id}/needs?page=2&limit=10&category_id={cat_id}&priority=HIGH"
    )

    assert response.status_code == 200
    assert response.json()["page"] == 2
    assert response.json()["limit"] == 10
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id,
        category_ids=[cat_id],
        priority=NeedPriority.HIGH,
        page=2,
        limit=10,
        current_user_id=uuid.UUID(_mock_citizen.id),
        current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_multiple_category_ids(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = NeedsListResponseDTO(
        needs=[], categories=[], page=1, limit=20, total=0
    )
    cat1 = uuid.uuid4()
    cat2 = uuid.uuid4()
    response = client_auth.get(
        f"/shelters/{_shelter_id}/needs?category_id={cat1}&category_id={cat2}"
    )

    assert response.status_code == 200
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id,
        category_ids=[cat1, cat2],
        priority=None,
        page=1,
        limit=20,
        current_user_id=uuid.UUID(_mock_citizen.id),
        current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_not_found_returns_404(client_auth, mock_service):
    mock_service.get_shelter_needs.side_effect = ShelterNotFoundException(
        "Shelter with id not found."
    )

    response = client_auth.get(f"/shelters/{_shelter_id}/needs")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_shelter_needs_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get(f"/shelters/{_shelter_id}/needs")

    assert response.status_code == 401


# ------------------------------
# POST /shelters/{shelter_id}/needs
# ------------------------------
def test_create_need_success(client_manager, mock_service):
    mock_service.create_need.return_value = _need_response

    response = client_manager.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 201
    assert response.json()["title"] == "Water bottles"
    assert response.json()["category_id"] == str(_need_response.category_id)
    mock_service.create_need.assert_awaited_once()


def test_create_need_permission_denied_returns_403(client_manager, mock_service):
    mock_service.create_need.side_effect = PermissionDeniedException(
        "You can only add needs to shelters you manage."
    )

    response = client_manager.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 403
    assert "shelters you manage" in response.json()["detail"]


def test_create_need_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.create_need.side_effect = ShelterNotFoundException(
        "Shelter with id not found."
    )

    response = client_manager.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_create_need_category_not_found_returns_404(client_manager, mock_service):
    mock_service.create_need.side_effect = CategoryNotFoundException("Category not found.")

    response = client_manager.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 404


def test_create_need_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 401


# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id}
# ------------------------------
def test_update_need_success(client_manager, mock_service):
    updated_need = _need_response.model_copy(update={"title": "Updated water bottles", "quantity_needed": 75})
    mock_service.update_need.return_value = updated_need

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}",
        json=_update_need_payload,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated water bottles"
    assert response.json()["quantity_needed"] == 75
    mock_service.update_need.assert_awaited_once()


def test_update_need_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = NeedNotFoundException("Need with id not found.")

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}",
        json=_update_need_payload,
    )

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_need_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = ShelterNotFoundException("Shelter not found.")

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}",
        json=_update_need_payload,
    )

    assert response.status_code == 404


def test_update_need_category_not_found_returns_404(client_manager, mock_service):
    mock_service.update_need.side_effect = CategoryNotFoundException("Category not found.")

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}",
        json=_update_need_payload,
    )

    assert response.status_code == 404


def test_update_need_permission_denied_returns_403(client_manager, mock_service):
    mock_service.update_need.side_effect = PermissionDeniedException(
        "You can only update needs in shelters you manage."
    )

    response = client_manager.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}",
        json=_update_need_payload,
    )

    assert response.status_code == 403
    assert "shelters you manage" in response.json()["detail"]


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


def test_update_need_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}", json=_update_need_payload
    )

    assert response.status_code == 401