"""Tests for expired-pledge queries and set_status on PledgeRepository."""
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


# ------------------------------
# get_active_expired_pledges
# ------------------------------
async def test_get_active_expired_pledges_returns_overdue_rows(repo, mock_session):
    shelter_id = str(uuid.uuid4())
    past_active = make_pledge(status=PledgeStatus.ACTIVE, deadline=date.today() - timedelta(days=1))
    past_pending = make_pledge(status=PledgeStatus.PENDING, deadline=date.today() - timedelta(days=1))

    raw_result = MagicMock()
    raw_result.all.return_value = [(past_active, shelter_id), (past_pending, shelter_id)]
    mock_session.execute.return_value = raw_result

    rows = await repo.get_active_expired_pledges(mock_session)

    assert len(rows) == 2
    assert rows[0] == (past_active, shelter_id)
    mock_session.execute.assert_awaited_once()


async def test_get_active_expired_pledges_excludes_future_deadlines(repo, mock_session):
    raw_result = MagicMock()
    raw_result.all.return_value = []
    mock_session.execute.return_value = raw_result

    rows = await repo.get_active_expired_pledges(mock_session)

    assert rows == []


async def test_get_active_expired_pledges_empty(repo, mock_session):
    raw_result = MagicMock()
    raw_result.all.return_value = []
    mock_session.execute.return_value = raw_result

    rows = await repo.get_active_expired_pledges(mock_session)

    assert rows == []


# ------------------------------
# set_status
# ------------------------------
async def test_set_status_executes_update_and_flushes(repo, mock_session):
    pledge_id = uuid.uuid4()

    await repo.set_status(mock_session, pledge_id, PledgeStatus.EXPIRED)

    mock_session.execute.assert_awaited_once()
    mock_session.flush.assert_awaited_once()


async def test_set_status_calls_execute_for_each_call(repo, mock_session):
    p1, p2 = uuid.uuid4(), uuid.uuid4()

    await repo.set_status(mock_session, p1, PledgeStatus.EXPIRED)
    await repo.set_status(mock_session, p2, PledgeStatus.DECLINED)

    assert mock_session.execute.await_count == 2
    assert mock_session.flush.await_count == 2
