import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid

from src.services.auth_service import AuthService
from src.models.user_model import User, UserRole
from src.dto.auth_dto import RegisterRequestDTO, LoginRequestDTO
from src.dto.shelter_dto import CreateShelterRequestDTO, AddressDTO
from src.models.shelter_model import Shelter
from src.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    UserBlockedException,
    InvalidRegistrationDataException,
)

pytestmark = pytest.mark.asyncio

# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_repo():
    return AsyncMock()

@pytest.fixture
def mock_shelter_repo():
    return AsyncMock()

@pytest.fixture
def auth_service(mock_repo, mock_shelter_repo):
    service = AuthService(
        repo=mock_repo,
        shelter_repo=mock_shelter_repo,
        jwt_secret="TEST_SECRET_KEY_32_CHARS_LONG_123456",
        jwt_expire_minutes=60,
    )
    service.pwd_context.hash = MagicMock(side_effect=lambda pw: f"hashed-{pw}")
    service.pwd_context.verify = MagicMock(side_effect=lambda pw, h: h == f"hashed-{pw}")
    return service

# ------------------------------
# Valid DTOs
# ------------------------------
valid_address = AddressDTO(street="Main St", city="Haifa", zip_code="12345")
valid_shelter = CreateShelterRequestDTO(
    name="Shelter",
    address=valid_address,
    latitude=0,
    longitude=0,
    max_capacity=10,
    status="OPEN",
    is_wheelchair_accessible=True,
    contact_phone="+1234567890",
    pet_friendly=True,
    opening_hours="9-5"
)

# ------------------------------
# Register Tests
# ------------------------------
@pytest.mark.parametrize(
    "role, shelter_data, expected_exception",
    [
        (UserRole.MANAGER, None, InvalidRegistrationDataException),
        (UserRole.CITIZEN, valid_shelter, InvalidRegistrationDataException),
        (UserRole.CITIZEN, None, None),
        (UserRole.MANAGER, valid_shelter, None),
    ]
)
async def test_register_validate_roles(auth_service, role, shelter_data, expected_exception):
    data = RegisterRequestDTO(
        full_name="Test User",
        phone_number="+1234567890",
        password="password",
        role=role,
        shelter=shelter_data
    )

    if expected_exception:
        with pytest.raises(expected_exception):
            await auth_service.register(data)
    else:
        auth_service.repo.get_by_phone_number.return_value = None
        auth_service.repo.create.return_value = User(
            id=uuid.uuid4(),
            full_name="Test User",
            phone_number="+1234567890",
            password_hash="hashed-password",
            role=role,
            no_show_count=0
        )
        auth_service.shelter_repo.create.return_value = Shelter(
            id=uuid.uuid4(), name="Shelter", manager_id=str(uuid.uuid4()), max_capacity=10, status="OPEN"
        )

        result = await auth_service.register(data)
        assert result.full_name == "Test User"
        auth_service.repo.create.assert_called_once()
        if role == UserRole.MANAGER:
            auth_service.shelter_repo.create.assert_called_once()

@pytest.mark.asyncio
async def test_register_existing_user(auth_service):
    data = RegisterRequestDTO(
        full_name="Test User",
        phone_number="+1234567890",
        password="password",
        role=UserRole.CITIZEN
    )
    auth_service.repo.get_by_phone_number.return_value = User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hashed-password",
        role=UserRole.CITIZEN,
        no_show_count=0
    )
    with pytest.raises(UserAlreadyExistsException):
        await auth_service.register(data)


# ------------------------------
# Login Tests
# ------------------------------
@pytest.mark.asyncio
async def test_login_success(auth_service):
    user = User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hashed-password",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=0
    )
    auth_service.repo.get_by_phone_number.return_value = user
    request = LoginRequestDTO(phone_number="+1234567890", password="password")
    response, token = await auth_service.login(request)
    assert response.full_name == user.full_name
    assert response.shelter_id is None
    assert token is not None


@pytest.mark.asyncio
async def test_login_manager_includes_shelter_id(auth_service):
    manager_id = uuid.uuid4()
    shelter_id = uuid.uuid4()
    user = User(
        id=manager_id,
        full_name="Manager User",
        phone_number="+1234567890",
        password_hash="hashed-password",
        role=UserRole.MANAGER,
        is_blocked=False,
        no_show_count=0,
    )
    auth_service.repo.get_by_phone_number.return_value = user
    auth_service.shelter_repo.get_by_manager_id.return_value = Shelter(
        id=shelter_id,
        name="Shelter",
        manager_id=str(manager_id),
        max_capacity=10,
        status="OPEN",
    )

    request = LoginRequestDTO(phone_number="+1234567890", password="password")
    response, token = await auth_service.login(request)

    assert response.shelter_id == shelter_id
    assert token is not None

@pytest.mark.asyncio
async def test_login_invalid_user(auth_service):
    auth_service.repo.get_by_phone_number.return_value = None
    request = LoginRequestDTO(phone_number="+1234567890", password="pw")
    with pytest.raises(UserNotFoundException):
        await auth_service.login(request)

@pytest.mark.asyncio
async def test_login_invalid_password(auth_service):
    user = User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hashed-password",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=0
    )
    auth_service.repo.get_by_phone_number.return_value = user
    request = LoginRequestDTO(phone_number="+1234567890", password="wrong")
    with pytest.raises(UserNotFoundException):
        await auth_service.login(request)

@pytest.mark.asyncio
async def test_login_blocked_user(auth_service):
    user = User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hashed-password",
        role=UserRole.CITIZEN,
        is_blocked=True,
        no_show_count=0
    )
    auth_service.repo.get_by_phone_number.return_value = user
    request = LoginRequestDTO(phone_number="+1234567890", password="password")
    with pytest.raises(UserBlockedException):
        await auth_service.login(request)