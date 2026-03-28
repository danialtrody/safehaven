import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dto.pledge_dto import (
    ContributorPledgeStatusCountsDTO,
    ManagerShelterContributorDTO,
    ManagerShelterContributorsListResponseDTO,
    MyShelterPledgesListResponseDTO,
    PledgeResponseDTO,
)
from src.exceptions import PermissionDeniedException, ShelterNotFoundException
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.routers.pledge_router import _require_manager
from src.services.pledge_service import get_pledge_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_manager_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()
_future_date = date.today() + timedelta(days=30)

_mock_manager = User(
    id=str(_manager_id), full_name="Manager", phone_number="+9876543210",
    password_hash="hash", role=UserRole.MANAGER,
)

_paginated_response = MyShelterPledgesListResponseDTO(
    pledges=[
        PledgeResponseDTO.model_validate({
            "id": uuid.uuid4(), "citizen_id": _user_id, "need_id": _need_id,
            "quantity": 5, "status": PledgeStatus.ACTIVE, "deadline": _future_date,
            "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
            "need": {"title": "Blankets"},
        })
    ],
    page=1, limit=20, total=1,
)

_contributors_response = ManagerShelterContributorsListResponseDTO(
    contributors=[
        ManagerShelterContributorDTO(
            id=_user_id, full_name="Citizen", phone_number="+1234567890",
            is_blocked=False,
            pledge_counts=ContributorPledgeStatusCountsDTO(
                active=2, cancelled=0, fulfilled=1, pending=0, declined=0, expired=3,
            ),
        )
    ]
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client_manager(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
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
# GET /manager/shelters/{shelter_id}/pledges
# ------------------------------
def test_list_shelter_pledges_for_management_success(client_manager, mock_service):
    mock_service.get_shelter_pledges_for_management.return_value = _paginated_response

    response = client_manager.get(f"/manager/shelters/{_shelter_id}/pledges")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["pledges"]) == 1
    mock_service.get_shelter_pledges_for_management.assert_awaited_once()


def test_list_shelter_pledges_for_management_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.get_shelter_pledges_for_management.side_effect = ShelterNotFoundException()
    response = client_manager.get(f"/manager/shelters/{_shelter_id}/pledges")
    assert response.status_code == 404


def test_list_shelter_pledges_for_management_permission_denied_returns_403(client_manager, mock_service):
    mock_service.get_shelter_pledges_for_management.side_effect = PermissionDeniedException()
    response = client_manager.get(f"/manager/shelters/{_shelter_id}/pledges")
    assert response.status_code == 403


def test_list_shelter_pledges_for_management_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get(f"/manager/shelters/{_shelter_id}/pledges")
    assert response.status_code == 401


# ------------------------------
# GET /manager/pledges/contributors
# ------------------------------
def test_get_my_shelter_contributors_success(client_manager, mock_service):
    mock_service.get_my_shelter_contributors.return_value = _contributors_response

    response = client_manager.get("/manager/pledges/contributors")

    assert response.status_code == 200
    data = response.json()
    assert len(data["contributors"]) == 1
    assert data["contributors"][0]["full_name"] == "Citizen"
    assert data["contributors"][0]["is_blocked"] is False
    assert data["contributors"][0]["pledge_counts"]["active"] == 2
    assert data["contributors"][0]["pledge_counts"]["expired"] == 3
    assert "password_hash" not in data["contributors"][0]
    mock_service.get_my_shelter_contributors.assert_awaited_once()


def test_get_my_shelter_contributors_shelter_not_found_returns_404(client_manager, mock_service):
    mock_service.get_my_shelter_contributors.side_effect = ShelterNotFoundException()
    response = client_manager.get("/manager/pledges/contributors")
    assert response.status_code == 404


def test_get_my_shelter_contributors_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get("/manager/pledges/contributors")
    assert response.status_code == 401
