import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.exc import IntegrityError

from src.services.user_service import UserService
from src.models.user_model import User, UserRole
from src.models.pledge_model import PledgeStatus
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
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
def mock_pledge_repo():
    mock = AsyncMock()
    mock.get_pledges_for_citizen_at_shelter_by_status.return_value = []
    return mock

@pytest.fixture
def mock_need_repo():
    return AsyncMock()

@pytest.fixture
def mock_notification_service():
    return AsyncMock()


@pytest.fixture
def user_service(mock_repo, mock_shelter_repo, mock_shelter_block_repo, mock_pledge_repo, mock_need_repo, mock_notification_service, mock_session_maker):
    return UserService(
        repo=mock_repo,
        shelter_repo=mock_shelter_repo,
        shelter_block_repo=mock_shelter_block_repo,
        pledge_repo=mock_pledge_repo,
        need_repo=mock_need_repo,
        notification_service=mock_notification_service,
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


async def test_set_block_status_cancels_pending_pledges(
    user_service, mock_repo, mock_pledge_repo, mock_need_repo
):
    mock_repo.get_by_id.return_value = existing_user
    pending_pledge = MagicMock()
    pending_pledge.id = str(uuid.uuid4())
    pending_pledge.need_id = str(uuid.uuid4())
    mock_pledge_repo.get_pledges_for_citizen_at_shelter_by_status.side_effect = [[], [pending_pledge]]

    block_dto = BlockUserRequestDTO(is_blocked=True)
    await user_service.set_block_status(existing_user_id, existing_shelter_id, block_dto)

    mock_pledge_repo.set_status.assert_awaited_once()
    _, pledge_id, status = mock_pledge_repo.set_status.call_args[0]
    assert pledge_id == uuid.UUID(pending_pledge.id)
    assert status == PledgeStatus.CANCELLED
    mock_need_repo.update.assert_not_awaited()

async def test_set_block_status_cancels_active_pledges(
    user_service, mock_repo, mock_pledge_repo, mock_need_repo, mock_shelter_block_repo
):
    mock_repo.get_by_id.return_value = existing_user
    active_pledge = MagicMock()
    active_pledge.id = str(uuid.uuid4())
    active_pledge.need_id = str(uuid.uuid4())
    active_pledge.quantity = 4
    mock_pledge_repo.get_pledges_for_citizen_at_shelter_by_status.side_effect = [[active_pledge], []]

    block_dto = BlockUserRequestDTO(is_blocked=True)
    await user_service.set_block_status(existing_user_id, existing_shelter_id, block_dto)

    mock_pledge_repo.set_status.assert_awaited_once()
    _, pledge_id, status = mock_pledge_repo.set_status.call_args[0]
    assert pledge_id == uuid.UUID(active_pledge.id)
    assert status == PledgeStatus.CANCELLED
    mock_need_repo.update.assert_awaited_once()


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


async def test_set_block_status_on_manager_raises_permission_denied(user_service, mock_repo):
    manager = User(
        id=existing_user_id,
        full_name="Manager",
        phone_number="+1234567890",
        password_hash="hashedpassword",
        role=UserRole.MANAGER,
    )
    mock_repo.get_by_id.return_value = manager

    block_dto = BlockUserRequestDTO(is_blocked=True)

    with pytest.raises(PermissionDeniedException):
        await user_service.set_block_status(existing_user_id, existing_shelter_id, block_dto)


# ──────────────────────────────────────────────────────────────────────────────
# Notification tests
# ──────────────────────────────────────────────────────────────────────────────

async def test_block_sends_citizen_and_manager_notifications(
    user_service, mock_repo, mock_notification_service
):
    mock_repo.get_by_id.return_value = existing_user  # citizen + manager same mock

    await user_service.set_block_status(
        existing_user_id, existing_shelter_id, BlockUserRequestDTO(is_blocked=True)
    )

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_unblock_sends_citizen_and_manager_notifications(
    user_service, mock_repo, mock_notification_service
):
    mock_repo.get_by_id.return_value = existing_user

    await user_service.set_block_status(
        existing_user_id, existing_shelter_id, BlockUserRequestDTO(is_blocked=False)
    )

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_block_citizen_notification_mentions_shelter(
    user_service, mock_repo, mock_notification_service
):
    mock_repo.get_by_id.return_value = existing_user

    await user_service.set_block_status(
        existing_user_id, existing_shelter_id, BlockUserRequestDTO(is_blocked=True)
    )

    # first call is to the citizen — check it mentions blocking
    first_call_message = mock_notification_service.send_whatsapp_message.call_args_list[0].args[1]
    assert "blocked" in first_call_message.lower()


async def test_unblock_citizen_notification_mentions_unblocked(
    user_service, mock_repo, mock_notification_service
):
    mock_repo.get_by_id.return_value = existing_user

    await user_service.set_block_status(
        existing_user_id, existing_shelter_id, BlockUserRequestDTO(is_blocked=False)
    )

    first_call_message = mock_notification_service.send_whatsapp_message.call_args_list[0].args[1]
    assert "unblocked" in first_call_message.lower()


async def test_block_no_manager_notification_when_manager_not_found(
    user_service, mock_repo, mock_notification_service
):
    # first get_by_id → citizen, second → manager not found
    mock_repo.get_by_id.side_effect = [existing_user, None]

    await user_service.set_block_status(
        existing_user_id, existing_shelter_id, BlockUserRequestDTO(is_blocked=True)
    )

    # only citizen notified
    assert mock_notification_service.send_whatsapp_message.await_count == 1


