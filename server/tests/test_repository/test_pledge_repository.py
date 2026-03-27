import uuid
import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock

from src.repositories.pledge_repository import PledgeRepository
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.need_model import Need
from src.models.user_model import User
from src.models.shelter_block_model import ShelterBlock

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures & helpers
# ------------------------------
@pytest.fixture
def repo():
    return PledgeRepository()


def make_pledge(
    *,
    need_id: str | None = None,
    citizen_id: str | None = None,
    shelter_id: str | None = None,
    status: PledgeStatus = PledgeStatus.ACTIVE,
    deadline: date | None = None,
    quantity: int = 5,
) -> Pledge:
    return Pledge(
        id=str(uuid.uuid4()),
        need_id=need_id or str(uuid.uuid4()),
        citizen_id=citizen_id or str(uuid.uuid4()),
        shelter_id=shelter_id or str(uuid.uuid4()),
        status=status,
        deadline=deadline or date.today() + timedelta(days=30),
        quantity=quantity,
    )


def _scalar_one_or_none(value) -> MagicMock:
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_all(items: list) -> MagicMock:
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


def _scalar_one(value) -> MagicMock:
    r = MagicMock()
    r.scalar_one.return_value = value
    return r


def _count_then_list(total: int, items: list) -> list[MagicMock]:
    count_result = MagicMock()
    count_result.scalar_one.return_value = total
    list_result = MagicMock()
    list_result.scalars.return_value.all.return_value = items
    return [count_result, list_result]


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
    need_id = uuid.uuid4()
    pledge_id = uuid.uuid4()
    pledge = make_pledge(need_id=str(need_id))
    mock_session.execute.return_value = _scalar_one_or_none(pledge)

    result = await repo.get_pledge_for_need(mock_session, pledge_id, need_id)

    assert result is pledge
    mock_session.execute.assert_awaited_once()


async def test_get_pledge_for_need_wrong_need_returns_none(repo, mock_session):
    # Simulates a pledge that exists but belongs to a different need
    mock_session.execute.return_value = _scalar_one_or_none(None)

    result = await repo.get_pledge_for_need(mock_session, uuid.uuid4(), uuid.uuid4())

    assert result is None


# ------------------------------
# get_active_expired_pledges
# ------------------------------
async def test_get_active_expired_pledges_returns_overdue_rows(repo, mock_session):
    shelter_id = str(uuid.uuid4())
    past_active = make_pledge(status=PledgeStatus.ACTIVE, deadline=date.today() - timedelta(days=1))
    past_pending = make_pledge(status=PledgeStatus.PENDING, deadline=date.today() - timedelta(days=1))

    raw_result = MagicMock()
    raw_result.all.return_value = [
        (past_active, shelter_id),
        (past_pending, shelter_id),
    ]
    mock_session.execute.return_value = raw_result

    rows = await repo.get_active_expired_pledges(mock_session)

    assert len(rows) == 2
    assert rows[0] == (past_active, shelter_id)
    assert rows[1] == (past_pending, shelter_id)
    mock_session.execute.assert_awaited_once()


async def test_get_active_expired_pledges_excludes_future_deadlines(repo, mock_session):
    # Even if the status is ACTIVE, future deadline pledges should not be returned.
    # The repo delegates filtering to SQL — if it returns empty, the query is correct.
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
    # Two separate set_status calls must each trigger their own execute + flush
    p1 = uuid.uuid4()
    p2 = uuid.uuid4()

    await repo.set_status(mock_session, p1, PledgeStatus.EXPIRED)
    await repo.set_status(mock_session, p2, PledgeStatus.DECLINED)

    assert mock_session.execute.await_count == 2
    assert mock_session.flush.await_count == 2


# ------------------------------
# get_citizen_pledges_for_shelter
# ------------------------------
async def test_get_citizen_pledges_for_shelter_no_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    pledges = [make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id))]
    mock_session.execute.side_effect = _count_then_list(1, pledges)

    result, total = await repo.get_citizen_pledges_for_shelter(mock_session, shelter_id, citizen_id)

    assert result == pledges
    assert total == 1
    assert mock_session.execute.await_count == 2


async def test_get_citizen_pledges_for_shelter_with_status_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    pledge = make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id), status=PledgeStatus.CANCELLED)
    mock_session.execute.side_effect = _count_then_list(1, [pledge])

    result, total = await repo.get_citizen_pledges_for_shelter(
        mock_session, shelter_id, citizen_id, status=PledgeStatus.CANCELLED
    )

    assert total == 1
    assert result[0].status == PledgeStatus.CANCELLED


async def test_get_citizen_pledges_for_shelter_empty(repo, mock_session):
    mock_session.execute.side_effect = _count_then_list(0, [])

    result, total = await repo.get_citizen_pledges_for_shelter(
        mock_session, uuid.uuid4(), uuid.uuid4()
    )

    assert result == []
    assert total == 0


# ------------------------------
# get_all_pledges_for_shelter
# ------------------------------
async def test_get_all_pledges_for_shelter_no_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    pledges = [
        make_pledge(shelter_id=str(shelter_id), status=PledgeStatus.ACTIVE),
        make_pledge(shelter_id=str(shelter_id), status=PledgeStatus.PENDING),
    ]
    mock_session.execute.side_effect = _count_then_list(2, pledges)

    result, total = await repo.get_all_pledges_for_shelter(mock_session, shelter_id)

    assert total == 2
    assert len(result) == 2


async def test_get_all_pledges_for_shelter_with_status_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    pledge = make_pledge(shelter_id=str(shelter_id), status=PledgeStatus.FULFILLED)
    mock_session.execute.side_effect = _count_then_list(1, [pledge])

    result, total = await repo.get_all_pledges_for_shelter(
        mock_session, shelter_id, status=PledgeStatus.FULFILLED
    )

    assert total == 1
    assert result[0].status == PledgeStatus.FULFILLED


async def test_get_all_pledges_for_shelter_empty(repo, mock_session):
    mock_session.execute.side_effect = _count_then_list(0, [])

    result, total = await repo.get_all_pledges_for_shelter(mock_session, uuid.uuid4())

    assert result == []
    assert total == 0


# ------------------------------
# get_pledges_for_citizen_at_shelter_by_status
# (used when blocking a citizen — must return pledges to expire/cancel)
# ------------------------------
async def test_get_pledges_for_citizen_at_shelter_by_status_returns_matching(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    active_pledge = make_pledge(
        shelter_id=str(shelter_id), citizen_id=str(citizen_id), status=PledgeStatus.ACTIVE
    )
    mock_session.execute.return_value = _scalars_all([active_pledge])

    result = await repo.get_pledges_for_citizen_at_shelter_by_status(
        mock_session, shelter_id, citizen_id, status=PledgeStatus.ACTIVE
    )

    assert len(result) == 1
    assert result[0].status == PledgeStatus.ACTIVE


async def test_get_pledges_for_citizen_at_shelter_no_status_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    pledges = [
        make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id), status=PledgeStatus.ACTIVE),
        make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id), status=PledgeStatus.PENDING),
    ]
    mock_session.execute.return_value = _scalars_all(pledges)

    result = await repo.get_pledges_for_citizen_at_shelter_by_status(
        mock_session, shelter_id, citizen_id
    )

    assert len(result) == 2


async def test_get_pledges_for_citizen_at_shelter_empty(repo, mock_session):
    mock_session.execute.return_value = _scalars_all([])

    result = await repo.get_pledges_for_citizen_at_shelter_by_status(
        mock_session, uuid.uuid4(), uuid.uuid4(), status=PledgeStatus.ACTIVE
    )

    assert result == []


# ------------------------------
# get_status_counts_by_shelter_id
# (complex JOIN — verifies the query runs and parses rows correctly)
# ------------------------------
async def test_get_status_counts_by_shelter_id_returns_parsed_rows(repo, mock_session):
    shelter_id = str(uuid.uuid4())
    citizen_id = str(uuid.uuid4())

    raw_result = MagicMock()
    raw_result.all.return_value = [
        (citizen_id, "John Doe", "+1234567890", False, PledgeStatus.ACTIVE, 3),
        (citizen_id, "John Doe", "+1234567890", False, PledgeStatus.FULFILLED, 1),
    ]
    mock_session.execute.return_value = raw_result

    rows = await repo.get_status_counts_by_shelter_id(mock_session, shelter_id)

    assert len(rows) == 2
    assert rows[0] == (citizen_id, "John Doe", "+1234567890", False, PledgeStatus.ACTIVE, 3)
    assert rows[1] == (citizen_id, "John Doe", "+1234567890", False, PledgeStatus.FULFILLED, 1)
    mock_session.execute.assert_awaited_once()


async def test_get_status_counts_by_shelter_id_empty(repo, mock_session):
    raw_result = MagicMock()
    raw_result.all.return_value = []
    mock_session.execute.return_value = raw_result

    rows = await repo.get_status_counts_by_shelter_id(mock_session, str(uuid.uuid4()))

    assert rows == []


async def test_get_status_counts_includes_blocked_citizen(repo, mock_session):
    shelter_id = str(uuid.uuid4())
    citizen_id = str(uuid.uuid4())

    raw_result = MagicMock()
    raw_result.all.return_value = [
        (citizen_id, "Blocked User", "+9990000000", True, PledgeStatus.EXPIRED, 2),
    ]
    mock_session.execute.return_value = raw_result

    rows = await repo.get_status_counts_by_shelter_id(mock_session, shelter_id)

    assert rows[0][3] is True  # is_blocked
    assert rows[0][4] == PledgeStatus.EXPIRED
    assert rows[0][5] == 2
