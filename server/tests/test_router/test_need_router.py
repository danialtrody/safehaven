import pytest
import uuid
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.need_service import get_need_service
from src.routers.need_router import _require_manager
from src.models.user_model import User, UserRole
from src.dto.need_dto import NeedResponseDTO
from src.exceptions import PermissionDeniedException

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


_mock_manager = User(
    id=str(_user_id),
    full_name="Manager",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.MANAGER,
    no_show_count=0,
    is_blocked=False,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_service():
    return AsyncMock()


@pytest.fixture
def client(mock_service):
    """Authenticated client with mocked need service."""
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
# POST /shelters/{shelter_id}/needs
# ------------------------------
def test_create_need_success(client, mock_service):
    mock_service.create_need.return_value = _need_response

    response = client.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 201
    assert response.json()["title"] == "Water bottles"
    assert response.json()["category_id"] == str(_need_response.category_id)
    mock_service.create_need.assert_awaited_once()


def test_create_need_permission_denied_returns_403(client, mock_service):
    mock_service.create_need.side_effect = PermissionDeniedException(
        "You can only add needs to shelters you manage."
    )

    response = client.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 403
    assert "shelters you manage" in response.json()["detail"]


def test_create_need_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post(f"/shelters/{_shelter_id}/needs", json=_need_payload)

    assert response.status_code == 401
