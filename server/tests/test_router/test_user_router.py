import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.user_service import get_user_service
from src.services.shelter_service import get_shelter_service
from src.dependencies.auth import extract_user_id_from_jwt
from src.repositories.user_repository import get_user_repository
from src.dto.user_dto import UpdateProfileResponseDTO, BlockUserResponseDTO, RecordNoShowResponseDTO
from src.dto.shelter_dto import ShelterResponseDTO
from src.models.user_model import User, UserRole
from src.models.shelter_model import ShelterStatus
from src.exceptions import PermissionDeniedException, UserNotFoundException

# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_target_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()

_mock_shelter = ShelterResponseDTO(
    id=_shelter_id,
    name="Manager Shelter",
    address={"street": "Main St", "city": "Haifa", "zip_code": "12345"},
    latitude=32.0,
    longitude=34.0,
    max_capacity=20,
    status=ShelterStatus.OPEN,
    is_wheelchair_accessible=True,
    contact_phone="+1234567890",
    pet_friendly=False,
)

_manager_user = User(
    id=str(_user_id),
    full_name="Manager User",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.MANAGER,
)

_citizen_user = User(
    id=str(_user_id),
    full_name="Citizen User",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.CITIZEN,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_service():
    return AsyncMock()


@pytest.fixture
def mock_shelter_service():
    service = AsyncMock()
    service.get_shelter_by_manager_id.return_value = _mock_shelter
    return service


@pytest.fixture
def manager_repo():
    repo = AsyncMock()
    repo.get_by_id.return_value = _manager_user
    return repo


@pytest.fixture
def citizen_repo():
    repo = AsyncMock()
    repo.get_by_id.return_value = _citizen_user
    return repo


@pytest.fixture
def client_as_manager(mock_service, mock_shelter_service, manager_repo):
    """Client authenticated as a MANAGER — passes require_role(MANAGER) check."""
    app.dependency_overrides[get_user_service] = lambda: mock_service
    app.dependency_overrides[get_shelter_service] = lambda: mock_shelter_service
    app.dependency_overrides[extract_user_id_from_jwt] = lambda: _user_id
    app.dependency_overrides[get_user_repository] = lambda: manager_repo
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_as_citizen(mock_service, citizen_repo):
    """Client authenticated as a CITIZEN — fails require_role(MANAGER) check."""
    app.dependency_overrides[get_user_service] = lambda: mock_service
    app.dependency_overrides[extract_user_id_from_jwt] = lambda: _user_id
    app.dependency_overrides[get_user_repository] = lambda: citizen_repo
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    """Client with no authentication cookie."""
    app.dependency_overrides[get_user_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# PATCH /users/self
# ------------------------------
def test_update_self_success(client_as_manager, mock_service):
    mock_service.update_profile.return_value = UpdateProfileResponseDTO(
        id=_user_id,
        full_name="New Name",
        phone_number="+1234567890",
    )

    response = client_as_manager.patch("/users/self", json={"full_name": "New Name"})

    assert response.status_code == 200
    assert response.json()["full_name"] == "New Name"
    mock_service.update_profile.assert_awaited_once()


def test_update_self_permission_denied_returns_403(client_as_manager, mock_service):
    mock_service.update_profile.side_effect = PermissionDeniedException("Forbidden")

    response = client_as_manager.patch("/users/self", json={"full_name": "New Name"})

    assert response.status_code == 403
    assert "Forbidden" in response.json()["detail"]


def test_update_self_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch("/users/self", json={"full_name": "New Name"})

    assert response.status_code == 401


# ------------------------------
# PATCH /users/{user_id}/block
# ------------------------------
def test_block_user_success_as_manager(client_as_manager, mock_service):
    mock_service.set_block_status.return_value = BlockUserResponseDTO(
        id=_target_user_id,
        full_name="Target User",
        phone_number="+9876543210",
        role="CITIZEN",
    )

    response = client_as_manager.patch(
        f"/users/{_target_user_id}/block", json={"is_blocked": True}
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Target User"
    mock_service.set_block_status.assert_awaited_once()


def test_block_user_as_citizen_returns_403(client_as_citizen):
    response = client_as_citizen.patch(
        f"/users/{_target_user_id}/block", json={"is_blocked": True}
    )

    assert response.status_code == 403


def test_block_user_not_found_returns_403(client_as_manager, mock_service):
    mock_service.set_block_status.side_effect = UserNotFoundException("Not found")

    response = client_as_manager.patch(
        f"/users/{_target_user_id}/block", json={"is_blocked": True}
    )

    assert response.status_code == 403


def test_block_user_permission_denied_returns_403(client_as_manager, mock_service):
    mock_service.set_block_status.side_effect = PermissionDeniedException("Forbidden")

    response = client_as_manager.patch(
        f"/users/{_target_user_id}/block", json={"is_blocked": True}
    )

    assert response.status_code == 403


def test_block_manager_target_returns_403(client_as_manager, mock_service):
    mock_service.set_block_status.side_effect = PermissionDeniedException("Block can only be applied to citizens")

    response = client_as_manager.patch(
        f"/users/{_target_user_id}/block", json={"is_blocked": True}
    )

    assert response.status_code == 403


# ------------------------------
# PATCH /users/{user_id}/no-show
# ------------------------------
def test_record_no_show_success_as_manager(client_as_manager, mock_service):
    mock_service.record_no_show.return_value = RecordNoShowResponseDTO(
        id=_target_user_id,
        full_name="Target User",
        phone_number="+9876543210",
        no_show_count=1,
    )

    response = client_as_manager.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 200
    assert response.json()["full_name"] == "Target User"
    mock_service.record_no_show.assert_awaited_once()


def test_record_no_show_as_citizen_returns_403(client_as_citizen):
    response = client_as_citizen.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 403


def test_record_no_show_permission_denied_returns_403(client_as_manager, mock_service):
    mock_service.record_no_show.side_effect = PermissionDeniedException("Cannot record no-show for an already blocked user")

    response = client_as_manager.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 403


def test_record_no_show_on_manager_target_returns_403(client_as_manager, mock_service):
    mock_service.record_no_show.side_effect = PermissionDeniedException("No-show can only be recorded for citizens")

    response = client_as_manager.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 403


def test_record_no_show_user_not_found_returns_403(client_as_manager, mock_service):
    mock_service.record_no_show.side_effect = UserNotFoundException("Not found")

    response = client_as_manager.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


def test_record_no_show_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(f"/users/{_target_user_id}/no-show")

    assert response.status_code == 401
