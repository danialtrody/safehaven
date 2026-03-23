import pytest
from unittest.mock import AsyncMock
import uuid
from sqlalchemy.exc import IntegrityError
from src.services.user_service import UserService
from src.models.user_model import User, UserRole
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
    RecordNoShowResponseDTO,
)


pytestmark = pytest.mark.asyncio

# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_repo():
    return AsyncMock()

@pytest.fixture
def user_service(mock_repo):
    return UserService(repo=mock_repo)

# ------------------------------
# Dummy user data
# ------------------------------
existing_user_id = uuid.uuid4()
existing_user = User(
    id=existing_user_id,
    full_name="Old Name",
    phone_number="+1234567890",
    password_hash="hashedpassword",
    role=UserRole.CITIZEN,
    is_blocked=False,
    no_show_count=0
)


# -----------------------------
# Tests for update_profile
# ------------------------------
async def test_update_profile_success(user_service, mock_repo):
    mock_repo.update_profile.return_value = existing_user

    update_dto = UpdateProfileRequestDTO(full_name="New Name")
    response = await user_service.update_profile(existing_user_id, update_dto)

    assert isinstance(response, UpdateProfileResponseDTO)
    assert response.full_name == existing_user.full_name
    mock_repo.update_profile.assert_awaited_once()

async def test_update_profile_with_password(user_service, mock_repo):
    mock_repo.update_profile.return_value = existing_user

    update_dto = UpdateProfileRequestDTO(password="newpassword")
    response = await user_service.update_profile(existing_user_id, update_dto)

    assert isinstance(response, UpdateProfileResponseDTO)
    mock_repo.update_profile.assert_awaited_once()
    called_data = mock_repo.update_profile.call_args[0][2] 
    assert "password_hash" in called_data

async def test_update_profile_permission_denied(user_service, mock_repo):
    mock_repo.update_profile.return_value = None

    update_dto = UpdateProfileRequestDTO(full_name="New Name")

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)

async def test_update_profile_integrity_error(user_service, mock_repo):
    mock_repo.update_profile.side_effect = IntegrityError("msg", "params", "orig")

    update_dto = UpdateProfileRequestDTO(full_name="New Name")

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)

# ------------------------------
# Tests for set_block_status
# ------------------------------
async def test_set_block_status_block_success(user_service, mock_repo):
    blocked_user = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=True,
        no_show_count=3,
    )
    mock_repo.set_block_status.return_value = blocked_user

    block_dto = BlockUserRequestDTO(is_blocked=True)
    response = await user_service.set_block_status(existing_user_id, block_dto)

    assert isinstance(response, BlockUserResponseDTO)
    assert response.is_blocked is True
    called_data = mock_repo.set_block_status.call_args[0][2]
    assert called_data == {"is_blocked": True}


async def test_set_block_status_unblock_resets_no_show_count(user_service, mock_repo):
    unblocked_user = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=0,
    )
    mock_repo.set_block_status.return_value = unblocked_user

    unblock_dto = BlockUserRequestDTO(is_blocked=False)
    response = await user_service.set_block_status(existing_user_id, unblock_dto)

    assert isinstance(response, BlockUserResponseDTO)
    assert response.is_blocked is False
    assert response.no_show_count == 0
    called_data = mock_repo.set_block_status.call_args[0][2]
    assert called_data == {"is_blocked": False, "no_show_count": 0}


async def test_set_block_status_user_not_found(user_service, mock_repo):
    mock_repo.set_block_status.return_value = None

    block_dto = BlockUserRequestDTO(is_blocked=True)

    from src.exceptions import UserNotFoundException

    with pytest.raises(UserNotFoundException):
        await user_service.set_block_status(existing_user_id, block_dto)


# ------------------------------
# Tests for record_no_show
# ------------------------------
async def test_record_no_show_success(user_service, mock_repo):
    citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=0,
    )
    updated_citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=1,
    )
    mock_repo.get_by_id.return_value = citizen
    mock_repo.increment_no_show_count.return_value = updated_citizen

    response = await user_service.record_no_show(existing_user_id)

    assert isinstance(response, RecordNoShowResponseDTO)
    assert response.no_show_count == 1
    assert response.is_blocked is False
    mock_repo.increment_no_show_count.assert_awaited_once()
    mock_repo.set_block_status.assert_not_awaited()


async def test_record_no_show_auto_blocks_at_3(user_service, mock_repo):
    citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=2,
    )
    after_increment = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=3,
    )
    after_block = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=True,
        no_show_count=3,
    )
    mock_repo.get_by_id.return_value = citizen
    mock_repo.increment_no_show_count.return_value = after_increment
    mock_repo.set_block_status.return_value = after_block

    response = await user_service.record_no_show(existing_user_id)

    assert response.no_show_count == 3
    assert response.is_blocked is True
    mock_repo.set_block_status.assert_awaited_once()
    args = mock_repo.set_block_status.call_args[0]
    assert args[1] == existing_user_id
    assert args[2] == {"is_blocked": True}


async def test_record_no_show_on_already_blocked_citizen_raises_permission_denied(user_service, mock_repo):
    blocked_citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
        is_blocked=True,
        no_show_count=3,
    )
    mock_repo.get_by_id.return_value = blocked_citizen

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.record_no_show(existing_user_id)

    mock_repo.increment_no_show_count.assert_not_awaited()


async def test_record_no_show_on_manager_raises_permission_denied(user_service, mock_repo):
    manager = User(
        id=existing_user_id,
        full_name="Manager",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.MANAGER,
        is_blocked=False,
        no_show_count=0,
    )
    mock_repo.get_by_id.return_value = manager

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.record_no_show(existing_user_id)

    mock_repo.increment_no_show_count.assert_not_awaited()


async def test_record_no_show_user_not_found(user_service, mock_repo):
    mock_repo.get_by_id.return_value = None

    from src.exceptions import UserNotFoundException

    with pytest.raises(UserNotFoundException):
        await user_service.record_no_show(existing_user_id)