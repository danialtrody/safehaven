import pytest
from unittest.mock import AsyncMock, ANY
from uuid import uuid4
from src.services.shelter_service import ShelterService
from src.models.shelter_model import Shelter
from src.models.user_model import User, UserRole
from src.dto.shelter_dto import CreateShelterRequestDTO, AddressDTO, ShelterResponseDTO
pytestmark = pytest.mark.asyncio

# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_repo():
    return AsyncMock()

@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.get_by_id.return_value = User(
        id=uuid4(),
        full_name="Manager",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.MANAGER,
        no_show_count=0,
    )
    return repo

@pytest.fixture
def shelter_service(mock_repo, mock_user_repo):
    return ShelterService(repo=mock_repo, user_repo=mock_user_repo)

# ------------------------------
# Valid DTO
# ------------------------------
valid_address = AddressDTO(street="Main St", city="Haifa", zip_code="12345")
valid_shelter_dto = CreateShelterRequestDTO(
    name="Shelter",
    address=valid_address,
    latitude=0.0,
    longitude=0.0,
    max_capacity=10,
    status="OPEN",
    is_wheelchair_accessible=True,
    contact_phone="+1234567890",
    pet_friendly=True,
    opening_hours="9-5"
)

# ------------------------------
# Tests
# ------------------------------
async def test_create_shelter_success(shelter_service, mock_repo, mock_user_repo):
    manager_id = uuid4()
    created_shelter = Shelter(
        id=uuid4(),
        name=valid_shelter_dto.name,
        street=valid_shelter_dto.address.street,
        city=valid_shelter_dto.address.city,
        zip_code=valid_shelter_dto.address.zip_code,
        latitude=valid_shelter_dto.latitude,
        longitude=valid_shelter_dto.longitude,
        max_capacity=valid_shelter_dto.max_capacity,
        status=valid_shelter_dto.status,
        is_wheelchair_accessible=valid_shelter_dto.is_wheelchair_accessible,
        contact_phone=valid_shelter_dto.contact_phone,
        pet_friendly=valid_shelter_dto.pet_friendly,
        opening_hours=valid_shelter_dto.opening_hours,
        manager_id=str(manager_id),
    )
    mock_repo.create.return_value = created_shelter
    shelter_service.repo = mock_repo
    shelter_service.user_repo = mock_user_repo

    response = await shelter_service.create_shelter(valid_shelter_dto, manager_id)

    assert isinstance(response, ShelterResponseDTO)
    assert response.name == valid_shelter_dto.name
    assert response.address.street == valid_shelter_dto.address.street


async def test_create_shelter_invalid_phone(shelter_service):
    from pydantic import ValidationError


    with pytest.raises(ValidationError):
        CreateShelterRequestDTO(
            name="Shelter",
            address=valid_address,
            latitude=0.0,
            longitude=0.0,
            max_capacity=10,
            status="OPEN",
            is_wheelchair_accessible=True,
            contact_phone="123",
            pet_friendly=True,
            opening_hours="9-5"
        )

async def test_create_shelter_repo_failure(shelter_service, mock_repo, mock_user_repo):
    manager_id = uuid4()
    mock_repo.create.side_effect = Exception("DB error")
    shelter_service.repo = mock_repo
    shelter_service.user_repo = mock_user_repo

    from pytest import raises
    with raises(Exception) as exc:
        await shelter_service.create_shelter(valid_shelter_dto, manager_id)
    assert str(exc.value) == "DB error"


# ------------------------------
# get_shelters
# ------------------------------
async def test_get_shelters_returns_list(shelter_service, mock_repo):
    shelter_id = uuid4()
    mock_repo.get_all_shelters.return_value = [
        Shelter(
            id=shelter_id,
            name="Shelter A",
            street="Main St",
            city="Haifa",
            zip_code="12345",
            latitude=32.0,
            longitude=34.0,
            max_capacity=10,
            status="OPEN",
            is_wheelchair_accessible=True,
            contact_phone="+1234567890",
            pet_friendly=False,
            opening_hours="9-5",
            manager_id=str(uuid4()),
        )
    ]

    result = await shelter_service.get_shelters()

    assert len(result.shelters) == 1
    assert result.shelters[0].name == "Shelter A"
    mock_repo.get_all_shelters.assert_awaited_once()


async def test_get_shelters_empty(shelter_service, mock_repo):
    mock_repo.get_all_shelters.return_value = []

    result = await shelter_service.get_shelters()

    assert result.shelters == []


async def test_get_shelters_passes_filters(shelter_service, mock_repo):
    mock_repo.get_all_shelters.return_value = []

    await shelter_service.get_shelters(city="TLV", status="OPEN", wheelchair=True)

    mock_repo.get_all_shelters.assert_awaited_once_with(
        ANY,
        city="TLV",
        status="OPEN",
        wheelchair=True,
        page=1,
        limit=20,
    )


# ------------------------------
# get_shelter_by_id
# ------------------------------
async def test_get_shelter_by_id_success(shelter_service, mock_repo):
    shelter_id = uuid4()
    mock_repo.get_by_id.return_value = Shelter(
        id=shelter_id,
        name="Found Shelter",
        street="Side St",
        city="Jerusalem",
        zip_code="91000",
        latitude=31.7,
        longitude=35.2,
        max_capacity=50,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+9720501234567",
        pet_friendly=True,
        opening_hours="24/7",
        manager_id=str(uuid4()),
    )

    result = await shelter_service.get_shelter_by_id(shelter_id)

    assert isinstance(result, ShelterResponseDTO)
    assert result.name == "Found Shelter"


async def test_get_shelter_by_id_not_found(shelter_service, mock_repo):
    from src.exceptions import ShelterNotFoundException

    mock_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await shelter_service.get_shelter_by_id(uuid4())


# ------------------------------
# update_shelter
# ------------------------------
async def test_update_shelter_success(shelter_service, mock_repo, mock_user_repo):
    from src.dto.shelter_dto import UpdateShelterRequestDTO

    shelter_id = uuid4()
    manager_id = uuid4()

    existing_shelter = Shelter(
        id=shelter_id,
        name="Old Name",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=32.0,
        longitude=34.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours="9-5",
        manager_id=str(manager_id),
    )
    updated_shelter = Shelter(
        id=shelter_id,
        name="New Name",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=32.0,
        longitude=34.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours="9-5",
        manager_id=str(manager_id),
    )

    mock_repo.get_by_id.return_value = existing_shelter
    mock_repo.update.return_value = updated_shelter

    dto = UpdateShelterRequestDTO(name="New Name")
    result = await shelter_service.update_shelter(shelter_id, dto, manager_id)

    assert isinstance(result, ShelterResponseDTO)
    assert result.name == "New Name"
    mock_repo.update.assert_awaited_once_with(ANY, shelter_id, {"name": "New Name"})


async def test_update_shelter_not_found(shelter_service, mock_repo):
    from src.exceptions import ShelterNotFoundException
    from src.dto.shelter_dto import UpdateShelterRequestDTO

    mock_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await shelter_service.update_shelter(uuid4(), UpdateShelterRequestDTO(status="OPEN"), uuid4())


async def test_update_shelter_permission_denied(shelter_service, mock_repo, mock_user_repo):
    from src.exceptions import PermissionDeniedException
    from src.dto.shelter_dto import UpdateShelterRequestDTO

    mock_user_repo.get_by_id.return_value = User(
        id=uuid4(),
        full_name="Citizen",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.CITIZEN,
        no_show_count=0,
    )

    with pytest.raises(PermissionDeniedException):
        await shelter_service.update_shelter(uuid4(), UpdateShelterRequestDTO(status="OPEN"), uuid4())


async def test_update_shelter_address_flattened(shelter_service, mock_repo, mock_user_repo):
    from src.dto.shelter_dto import UpdateShelterRequestDTO, UpdateAddressDTO

    shelter_id = uuid4()
    manager_id = uuid4()

    mock_repo.get_by_id.return_value = Shelter(
        id=shelter_id,
        name="Shelter",
        street="Old St",
        city="Old City",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        manager_id=str(manager_id),
    )
    mock_repo.update.return_value = Shelter(
        id=shelter_id,
        name="Shelter",
        street="New St",
        city="New City",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        manager_id=str(manager_id),
    )

    dto = UpdateShelterRequestDTO(address=UpdateAddressDTO(street="New St", city="New City"))
    await shelter_service.update_shelter(shelter_id, dto, manager_id)

    mock_repo.update.assert_awaited_once_with(
        ANY, shelter_id, {"street": "New St", "city": "New City"}
    )


async def test_update_shelter_empty_body_returns_unchanged(shelter_service, mock_repo, mock_user_repo):
    from src.dto.shelter_dto import UpdateShelterRequestDTO

    shelter_id = uuid4()
    manager_id = uuid4()

    existing_shelter = Shelter(
        id=shelter_id,
        name="Unchanged",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        manager_id=str(manager_id),
    )
    mock_repo.get_by_id.return_value = existing_shelter

    result = await shelter_service.update_shelter(shelter_id, UpdateShelterRequestDTO(), manager_id)

    mock_repo.update.assert_not_awaited()
    assert result.name == "Unchanged"


async def test_update_shelter_wrong_manager_raises_permission_denied(shelter_service, mock_repo, mock_user_repo):
    from src.exceptions import PermissionDeniedException
    from src.dto.shelter_dto import UpdateShelterRequestDTO

    shelter_id = uuid4()
    manager_id = uuid4()
    different_manager_id = uuid4()

    mock_repo.get_by_id.return_value = Shelter(
        id=shelter_id,
        name="Shelter",
        street="Main St",
        city="Haifa",
        zip_code="12345",
        latitude=0.0,
        longitude=0.0,
        max_capacity=10,
        status="OPEN",
        is_wheelchair_accessible=False,
        contact_phone="+1234567890",
        pet_friendly=False,
        manager_id=str(different_manager_id),
    )

    with pytest.raises(PermissionDeniedException):
        await shelter_service.update_shelter(shelter_id, UpdateShelterRequestDTO(name="Hack"), manager_id)