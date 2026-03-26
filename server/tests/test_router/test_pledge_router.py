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
    PledgesListResponseDTO,
)
from src.exceptions import (
    NeedFullyPledgedException,
    NeedNotFoundException,
    PermissionDeniedException,
    CitizenBlockedAtShelterException,
    PledgePendingAlreadyExistsException,
    ShelterNotFoundException,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.routers.pledge_router import _require_citizen, _require_manager
from src.services.pledge_service import get_pledge_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_manager_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()
_future_date = date.today() + timedelta(days=30)

_pledge_payload = {
    "quantity": 5,
    "deadline": str(_future_date),
}

_pledge_response = PledgesListResponseDTO(
    pledges=[
        PledgeResponseDTO.model_validate(
            {
                "id": uuid.uuid4(),
                "citizen_id": _user_id,
                "need_id": _need_id,
                "quantity": 5,
                "status": PledgeStatus.ACTIVE,
                "deadline": _future_date,
                "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
            }
        )
    ]
)

_mock_citizen = User(
    id=str(_user_id),
    full_name="Citizen",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.CITIZEN,
)

_mock_manager = User(
    id=str(_manager_id),
    full_name="Manager",
    phone_number="+9876543210",
    password_hash="hash",
    role=UserRole.MANAGER,
)

_paginated_response = MyShelterPledgesListResponseDTO(
    pledges=[
        PledgeResponseDTO.model_validate(
            {
                "id": uuid.uuid4(),
                "citizen_id": _user_id,
                "need_id": _need_id,
                "quantity": 5,
                "status": PledgeStatus.ACTIVE,
                "deadline": _future_date,
                "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
            }
        )
    ],
    page=1,
    limit=20,
    total=1,
)

_contributors_response = ManagerShelterContributorsListResponseDTO(
    contributors=[
        ManagerShelterContributorDTO(
            id=_user_id,
            full_name="Citizen",
            phone_number="+1234567890",
            pledge_counts=ContributorPledgeStatusCountsDTO(
                active=2,
                cancelled=0,
                fulfilled=1,
                pending=0,
                declined=0,
                expired=3,
            ),
        )
    ]
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_citizen] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_manager(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# POST /shelters/{shelter_id}/needs/{need_id}/pledges
# ------------------------------
def test_create_pledge_success(client, mock_service):
    mock_service.create_pledge.return_value = _pledge_response

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 201
    data = response.json()
    assert "pledges" in data
    assert len(data["pledges"]) == 1
    assert data["pledges"][0]["quantity"] == 5
    assert data["pledges"][0]["status"] == "ACTIVE"
    assert data["pledges"][0]["deadline"] == str(_future_date)
    mock_service.create_pledge.assert_awaited_once()


def test_create_pledge_with_overflow_returns_two_pledges(client, mock_service):
    overflow_response = PledgesListResponseDTO(
        pledges=[
            PledgeResponseDTO.model_validate(
                {
                    "id": uuid.uuid4(),
                    "citizen_id": _user_id,
                    "need_id": _need_id,
                    "quantity": 2,
                    "status": PledgeStatus.ACTIVE,
                    "deadline": _future_date,
                    "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
                }
            ),
            PledgeResponseDTO.model_validate(
                {
                    "id": uuid.uuid4(),
                    "citizen_id": _user_id,
                    "need_id": _need_id,
                    "quantity": 3,
                    "status": PledgeStatus.PENDING,
                    "deadline": _future_date,
                    "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
                }
            ),
        ]
    )
    mock_service.create_pledge.return_value = overflow_response

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 201
    data = response.json()
    assert "pledges" in data
    assert len(data["pledges"]) == 2
    assert data["pledges"][0]["status"] == "ACTIVE"
    assert data["pledges"][1]["status"] == "PENDING"


def test_create_pledge_shelter_not_found_returns_404(client, mock_service):
    mock_service.create_pledge.side_effect = ShelterNotFoundException("Shelter not found.")

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 404


def test_create_pledge_need_not_found_returns_404(client, mock_service):
    mock_service.create_pledge.side_effect = NeedNotFoundException("Need not found.")

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 404


def test_create_pledge_fully_pledged_returns_409(client, mock_service):
    mock_service.create_pledge.side_effect = NeedFullyPledgedException()

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 409


def test_create_pledge_pending_exists_returns_409(client, mock_service):
    mock_service.create_pledge.side_effect = PledgePendingAlreadyExistsException()

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 409



def test_create_pledge_citizen_blocked_returns_403(client, mock_service):
    mock_service.create_pledge.side_effect = CitizenBlockedAtShelterException()

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 403


def test_create_pledge_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 401


# ------------------------------
# GET /manager/shelters/{shelter_id}/pledges
# ------------------------------
def test_list_shelter_pledges_for_management_success(client_manager, mock_service):
    mock_service.get_shelter_pledges_for_management.return_value = _paginated_response

    response = client_manager.get(f"/manager/shelters/{_shelter_id}/pledges")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["page"] == 1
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


def test_get_my_shelter_contributors_success(client_manager, mock_service):
    mock_service.get_my_shelter_contributors.return_value = _contributors_response

    response = client_manager.get("/manager/pledges/contributors")

    assert response.status_code == 200
    data = response.json()
    assert "contributors" in data
    assert len(data["contributors"]) == 1
    assert data["contributors"][0]["full_name"] == "Citizen"
    assert data["contributors"][0]["phone_number"] == "+1234567890"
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


# ------------------------------
# GET /shelters/{shelter_id}/pledges/self
# ------------------------------
def test_get_my_pledges_for_shelter_success(client, mock_service):
    mock_service.get_my_pledges_for_shelter.return_value = _paginated_response

    response = client.get(f"/shelters/{_shelter_id}/pledges/self")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["page"] == 1
    assert len(data["pledges"]) == 1
    mock_service.get_my_pledges_for_shelter.assert_awaited_once()


def test_get_my_pledges_for_shelter_shelter_not_found_returns_404(client, mock_service):
    mock_service.get_my_pledges_for_shelter.side_effect = ShelterNotFoundException()

    response = client.get(f"/shelters/{_shelter_id}/pledges/self")

    assert response.status_code == 404


def test_get_my_pledges_for_shelter_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get(f"/shelters/{_shelter_id}/pledges/self")

    assert response.status_code == 401
