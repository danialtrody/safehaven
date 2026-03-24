import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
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
from src.exceptions import PermissionDeniedException, UserNotFoundException


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_session_maker(mock_session):
    session_cm = AsyncMock()
    session_cm.__aenter__ = AsyncMock(return_value=mock_session)
    session_cm.__aexit__ = AsyncMock(return_value=False)
    maker = MagicMock(return_value=session_cm)
    return maker

@pytest.fixture
def mock_repo():
    return AsyncMock()

@pytest.fixture
def mock_shelter_repo():
    mock = AsyncMock()
    mock.get_by_manager_id.return_value = MagicMock(id=str(existing_shelter_id))
    return mock

@pytest.fixture
def mock_shelter_block_repo():
    return AsyncMock()

@pytest.fixture
def user_service(mock_repo, mock_shelter_repo, mock_shelter_block_repo, mock_session_maker):
    return UserService(
        repo=mock_repo,
        shelter_repo=mock_shelter_repo,
        shelter_block_repo=mock_shelter_block_repo,
        session_maker=mock_session_maker,
    )

# ------------------------------
# Dummy user data
# ------------------------------
existing_user_id = uuid.uuid4()
existing_shelter_id = uuid.uuid4()
existing_user = User(
    id=existing_user_id,
    full_name="Old Name",
    phone_number="+1234567890",
    password_hash="hashedpassword",
    role=UserRole.CITIZEN,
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

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)

async def test_update_profile_integrity_error(user_service, mock_repo):
    mock_repo.update_profile.side_effect = IntegrityError("msg", "params", "orig")

    update_dto = UpdateProfileRequestDTO(full_name="New Name")

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)


# ------------------------------
# Tests for set_block_status
# ------------------------------
async def test_set_block_status_block_success(user_service, mock_repo, mock_shelter_block_repo):
    mock_repo.get_by_id.return_value = existing_user

    block_dto = BlockUserRequestDTO(is_blocked=True)
    response = await user_service.set_block_status(existing_user_id, existing_shelter_id, block_dto)

    assert isinstance(response, BlockUserResponseDTO)
    mock_shelter_block_repo.block.assert_awaited_once()
    mock_shelter_block_repo.unblock.assert_not_awaited()


async def test_set_block_status_unblock_success(user_service, mock_repo, mock_shelter_block_repo):
    mock_repo.get_by_id.return_value = existing_user

    unblock_dto = BlockUserRequestDTO(is_blocked=False)
    response = await user_service.set_block_status(existing_user_id, existing_shelter_id, unblock_dto)

    assert isinstance(response, BlockUserResponseDTO)
    mock_shelter_block_repo.unblock.assert_awaited_once()
    mock_shelter_block_repo.block.assert_not_awaited()


async def test_set_block_status_user_not_found(user_service, mock_repo):
    mock_repo.get_by_id.return_value = None

    block_dto = BlockUserRequestDTO(is_blocked=True)

    with pytest.raises(UserNotFoundException):
        await user_service.set_block_status(existing_user_id, existing_shelter_id, block_dto)


# ------------------------------
# Tests for record_no_show
# ------------------------------
async def test_record_no_show_success(user_service, mock_repo, mock_shelter_block_repo):
    citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
    )
    mock_repo.get_by_id.return_value = citizen
    mock_shelter_block_repo.is_blocked.return_value = False

    block_entry = MagicMock()
    block_entry.no_show_count = 1
    mock_shelter_block_repo.increment_no_show.return_value = block_entry

    response = await user_service.record_no_show(existing_user_id, existing_shelter_id)

    assert isinstance(response, RecordNoShowResponseDTO)
    mock_shelter_block_repo.increment_no_show.assert_awaited_once()


async def test_record_no_show_auto_blocks_at_3(user_service, mock_repo, mock_shelter_block_repo):
    citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
    )
    mock_repo.get_by_id.return_value = citizen
    mock_shelter_block_repo.is_blocked.return_value = False

    block_entry = MagicMock()
    block_entry.no_show_count = 3
    mock_shelter_block_repo.increment_no_show.return_value = block_entry

    await user_service.record_no_show(existing_user_id, existing_shelter_id)

    mock_shelter_block_repo.block.assert_awaited_once()


async def test_record_no_show_on_already_blocked_citizen_raises_permission_denied(
    user_service, mock_repo, mock_shelter_block_repo
):
    citizen = User(
        id=existing_user_id,
        full_name="Old Name",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.CITIZEN,
    )
    mock_repo.get_by_id.return_value = citizen
    mock_shelter_block_repo.is_blocked.return_value = True

    with pytest.raises(PermissionDeniedException):
        await user_service.record_no_show(existing_user_id, existing_shelter_id)

    mock_shelter_block_repo.increment_no_show.assert_not_awaited()


async def test_record_no_show_on_manager_raises_permission_denied(user_service, mock_repo):
    manager = User(
        id=existing_user_id,
        full_name="Manager",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.MANAGER,
    )
    mock_repo.get_by_id.return_value = manager

    with pytest.raises(PermissionDeniedException):
        await user_service.record_no_show(existing_user_id, existing_shelter_id)


async def test_record_no_show_user_not_found(user_service, mock_repo):
    mock_repo.get_by_id.return_value = None

    with pytest.raises(UserNotFoundException):
        await user_service.record_no_show(existing_user_id, existing_shelter_id)
