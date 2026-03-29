"""Tests for single-row lookup queries on PledgeRepository."""
import uuid
import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock

from src.repositories.pledge_repository import PledgeRepository
from src.models.pledge_model import Pledge, PledgeStatus


# ------------------------------
# Fixtures & helpers
# ------------------------------
@pytest.fixture
def repo():
    return PledgeRepository()


def make_pledge(*, need_id=None, citizen_id=None, shelter_id=None,
                status=PledgeStatus.ACTIVE, deadline=None, quantity=5):
    return Pledge(
        id=str(uuid.uuid4()),
        need_id=need_id or str(uuid.uuid4()),
        citizen_id=citizen_id or str(uuid.uuid4()),
        shelter_id=shelter_id or str(uuid.uuid4()),
        status=status,
        deadline=deadline or date.today() + timedelta(days=30),
        quantity=quantity,
    )


def _scalar_one_or_none(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


# ------------------------------
# get_pending_pledge_for_need
# ------------------------------
async def test_get_pending_pledge_for_need_found(repo, mock_session):
    need_id = uuid.uuid4()
    pledge = make_pledge(need_id=str(need_id), status=PledgeStatus.PENDING)
    mock_session.execute.return_value = _scalar_one_or_none(pledge)

    result = await repo.get_pending_pledge_for_need(mock_session, need_id)

    assert result is pledge
    mock_session.execute.assert_awaited_once()


async def test_get_pending_pledge_for_need_not_found(repo, mock_session):
    mock_session.execute.return_value = _scalar_one_or_none(None)

    result = await repo.get_pending_pledge_for_need(mock_session, uuid.uuid4())

    assert result is None


# ------------------------------
# get_pledge_for_need
# ------------------------------
async def test_get_pledge_for_need_found(repo, mock_session):
    need_id, pledge_id = uuid.uuid4(), uuid.uuid4()
    pledge = make_pledge(need_id=str(need_id))
    mock_session.execute.return_value = _scalar_one_or_none(pledge)

    result = await repo.get_pledge_for_need(mock_session, pledge_id, need_id)

    assert result is pledge
    mock_session.execute.assert_awaited_once()


async def test_get_pledge_for_need_wrong_need_returns_none(repo, mock_session):
    mock_session.execute.return_value = _scalar_one_or_none(None)

    result = await repo.get_pledge_for_need(mock_session, uuid.uuid4(), uuid.uuid4())

    assert result is None
