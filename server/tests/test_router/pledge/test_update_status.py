import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dto.pledge_dto import PledgeStatusResponseDTO
from src.exceptions import (
    CitizenBlockedAtShelterException,
    InvalidPledgeStatusTransitionException,
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    ShelterNotFoundException,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.services.pledge_service import get_pledge_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_manager_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()
_pledge_id = uuid.uuid4()

_mock_citizen = User(
    id=str(_user_id), full_name="Citizen", phone_number="+1234567890",
    password_hash="hash", role=UserRole.CITIZEN,
)
_mock_manager = User(
    id=str(_manager_id), full_name="Manager", phone_number="+9876543210",
    password_hash="hash", role=UserRole.MANAGER,
)

_patch_url = f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/status"


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client_citizen_auth(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[get_authenticated_user_by_jwt] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_manager_auth(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[get_authenticated_user_by_jwt] = lambda: _mock_manager
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/status
# ------------------------------
def test_update_pledge_status_as_citizen_success(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.return_value = PledgeStatusResponseDTO(
        id=_pledge_id, status=PledgeStatus.CANCELLED
    )

    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    assert response.json()["id"] == str(_pledge_id)
    mock_service.update_pledge_status.assert_awaited_once()


def test_update_pledge_status_as_manager_success(client_manager_auth, mock_service):
    mock_service.update_pledge_status.return_value = PledgeStatusResponseDTO(
        id=_pledge_id, status=PledgeStatus.ACTIVE
    )

    response = client_manager_auth.patch(_patch_url, json={"status": "ACTIVE"})

    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"


def test_update_pledge_status_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 401


def test_update_pledge_status_shelter_not_found_returns_404(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.side_effect = ShelterNotFoundException()
    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 404


def test_update_pledge_status_need_not_found_returns_404(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.side_effect = NeedNotFoundException()
    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 404


def test_update_pledge_status_pledge_not_found_returns_404(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.side_effect = PledgeNotFoundException()
    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 404


def test_update_pledge_status_permission_denied_returns_403(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.side_effect = PermissionDeniedException()
    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 403


def test_update_pledge_status_citizen_blocked_returns_403(client_citizen_auth, mock_service):
    mock_service.update_pledge_status.side_effect = CitizenBlockedAtShelterException()
    response = client_citizen_auth.patch(_patch_url, json={"status": "CANCELLED"})
    assert response.status_code == 403


def test_update_pledge_status_invalid_transition_returns_422(client_manager_auth, mock_service):
    mock_service.update_pledge_status.side_effect = InvalidPledgeStatusTransitionException(
        "Cannot transition from ACTIVE to DECLINED."
    )
    response = client_manager_auth.patch(_patch_url, json={"status": "ACTIVE"})
    assert response.status_code == 422


def test_update_pledge_status_invalid_status_value_returns_422(client_citizen_auth):
    response = client_citizen_auth.patch(_patch_url, json={"status": "INVALID_STATUS"})
    assert response.status_code == 422


def test_update_pledge_status_missing_body_returns_422(client_citizen_auth):
    response = client_citizen_auth.patch(_patch_url, json={})
    assert response.status_code == 422
