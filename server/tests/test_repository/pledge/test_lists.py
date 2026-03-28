"""Tests for paginated and bulk list queries on PledgeRepository."""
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


def _scalars_all(items):
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


def _count_then_list(total, items):
    count_result = MagicMock()
    count_result.scalar_one.return_value = total
    list_result = MagicMock()
    list_result.scalars.return_value.all.return_value = items
    return [count_result, list_result]


# ------------------------------
# get_citizen_pledges_for_shelter
# ------------------------------
async def test_get_citizen_pledges_for_shelter_no_filter(repo, mock_session):
    shelter_id, citizen_id = uuid.uuid4(), uuid.uuid4()
    pledges = [make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id))]
    mock_session.execute.side_effect = _count_then_list(1, pledges)

    result, total = await repo.get_citizen_pledges_for_shelter(mock_session, shelter_id, citizen_id)

    assert result == pledges
    assert total == 1
    assert mock_session.execute.await_count == 2


async def test_get_citizen_pledges_for_shelter_with_status_filter(repo, mock_session):
    shelter_id, citizen_id = uuid.uuid4(), uuid.uuid4()
    pledge = make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id),
                         status=PledgeStatus.CANCELLED)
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
# ------------------------------
async def test_get_pledges_for_citizen_at_shelter_by_status_returns_matching(repo, mock_session):
    shelter_id, citizen_id = uuid.uuid4(), uuid.uuid4()
    active_pledge = make_pledge(shelter_id=str(shelter_id), citizen_id=str(citizen_id),
                                status=PledgeStatus.ACTIVE)
    mock_session.execute.return_value = _scalars_all([active_pledge])

    result = await repo.get_pledges_for_citizen_at_shelter_by_status(
        mock_session, shelter_id, citizen_id, status=PledgeStatus.ACTIVE
    )

    assert len(result) == 1
    assert result[0].status == PledgeStatus.ACTIVE


async def test_get_pledges_for_citizen_at_shelter_no_status_filter(repo, mock_session):
    shelter_id, citizen_id = uuid.uuid4(), uuid.uuid4()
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
    assert rows[0][4] == PledgeStatus.ACTIVE
    assert rows[0][5] == 3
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
