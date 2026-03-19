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
    user_service.repo = mock_repo

    response = await user_service.update_profile(existing_user_id, update_dto)

    assert isinstance(response, UpdateProfileResponseDTO)
    assert response.full_name == existing_user.full_name 
    mock_repo.update_profile.assert_awaited_once()

async def test_update_profile_with_password(user_service, mock_repo):
    mock_repo.update_profile.return_value = existing_user

    update_dto = UpdateProfileRequestDTO(password="newpassword")
    user_service.repo = mock_repo

    response = await user_service.update_profile(existing_user_id, update_dto)

    assert isinstance(response, UpdateProfileResponseDTO)
    mock_repo.update_profile.assert_awaited_once()
    called_data = mock_repo.update_profile.call_args[0][2] 
    assert "password_hash" in called_data

async def test_update_profile_permission_denied(user_service, mock_repo):
    mock_repo.update_profile.return_value = None
    user_service.repo = mock_repo

    update_dto = UpdateProfileRequestDTO(full_name="New Name")

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)

async def test_update_profile_integrity_error(user_service, mock_repo):
    mock_repo.update_profile.side_effect = IntegrityError("msg", "params", "orig")
    user_service.repo = mock_repo

    update_dto = UpdateProfileRequestDTO(full_name="New Name")

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.update_profile(existing_user_id, update_dto)

# ------------------------------
# Tests for set_block_status
# ------------------------------
async def test_set_block_status_success(user_service, mock_repo):
    mock_repo.set_block_status.return_value = existing_user
    user_service.repo = mock_repo

    block_dto = BlockUserRequestDTO(is_blocked=True)
    response = await user_service.set_block_status(existing_user_id, block_dto)

    assert isinstance(response, BlockUserResponseDTO)
    mock_repo.set_block_status.assert_awaited_once()

async def test_set_block_status_permission_denied(user_service, mock_repo):
    mock_repo.set_block_status.return_value = None
    user_service.repo = mock_repo

    block_dto = BlockUserRequestDTO(is_blocked=True)

    from src.exceptions import PermissionDeniedException

    with pytest.raises(PermissionDeniedException):
        await user_service.set_block_status(existing_user_id, block_dto)