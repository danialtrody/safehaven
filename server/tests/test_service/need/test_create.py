from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.services.need_service import NeedService
from src.exceptions import (
    CategoryNotFoundException,
    NeedAlreadyExistsException,
    PermissionDeniedException,
    ShelterNotFoundException,
)
from src.models.category_model import Category
from src.models.shelter_model import Shelter, ShelterStatus
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO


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
def need_service(mock_need_repo, mock_shelter_repo, mock_category_repo):
    return NeedService(
        repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
        category_repo=mock_category_repo,
    )


valid_need_dto = CreateNeedRequestDTO(
    title="Water bottles",
    description="Bottled water for shelter residents",
    category_id=uuid4(),
    quantity_needed=50,
    current_quantity=0,
    priority="NORMAL",
)


# ------------------------------
# Tests
# ------------------------------
async def test_create_need_success(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_category_repo.get_by_id.return_value = Category(
        id=str(valid_need_dto.category_id), name="FOOD",
    )
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id), name="Test Shelter", street="Test Street",
        city="Test City", zip_code="00000", latitude=0.0, longitude=0.0,
        max_capacity=100, status=ShelterStatus.OPEN, is_wheelchair_accessible=False,
        contact_phone="0500000000", pet_friendly=False, opening_hours=None,
        manager_id=str(manager_id),
    )
    mock_need_repo.title_exists_in_shelter.return_value = False
    mock_need_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()), title=valid_need_dto.title,
        description=valid_need_dto.description,
        category_id=str(valid_need_dto.category_id),
        quantity_needed=valid_need_dto.quantity_needed,
        quantity_pledged=0,
        current_quantity=valid_need_dto.current_quantity,
        priority="NORMAL", shelter_id=str(shelter_id),
    )

    response = await need_service.create_need(shelter_id, manager_id, valid_need_dto)

    assert isinstance(response, NeedResponseDTO)
    assert response.title == valid_need_dto.title
    assert response.category_id == valid_need_dto.category_id


async def test_create_need_shelter_not_found(need_service, mock_shelter_repo, mock_category_repo):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await need_service.create_need(uuid4(), uuid4(), valid_need_dto)


async def test_create_need_shelter_not_owned_by_manager(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = Shelter(
        id=str(shelter_id), name="Test Shelter", street="Test Street",
        city="Test City", zip_code="00000", latitude=0.0, longitude=0.0,
        max_capacity=100, status=ShelterStatus.OPEN, is_wheelchair_accessible=False,
        contact_phone="0500000000", pet_friendly=False, opening_hours=None,
        manager_id=str(uuid4()),  # different manager
    )

    with pytest.raises(PermissionDeniedException):
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)


async def test_create_need_category_not_found(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_need_repo.title_exists_in_shelter.return_value = False
    mock_category_repo.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundException):
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)


async def test_create_need_duplicate_title(
    need_service, mock_need_repo, mock_shelter_repo, mock_category_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(manager_id=str(manager_id))
    mock_category_repo.get_by_id.return_value = SimpleNamespace(id=str(valid_need_dto.category_id), name="FOOD")
    mock_need_repo.title_exists_in_shelter.return_value = True

    with pytest.raises(NeedAlreadyExistsException):
        await need_service.create_need(shelter_id, manager_id, valid_need_dto)


async def test_create_need_invalid_priority():
    with pytest.raises(ValidationError):
        CreateNeedRequestDTO(
            title="Water bottles",
            description="Bottled water for shelter residents",
            category_id=uuid4(),
            quantity_needed=50,
            current_quantity=0,
            priority="X",
        )
