from unittest.mock import AsyncMock, patch
import pytest

import src.scheduler as scheduler_module
from src.scheduler import (
    _expire_overdue_pledges_job,
    _send_deadline_reminders_job,
    start_scheduler,
    stop_scheduler,
)


@pytest.mark.asyncio
async def test_start_scheduler_registers_job():
    start_scheduler()
    assert scheduler_module.scheduler.get_job("expire_overdue_pledges") is not None
    assert scheduler_module.scheduler.get_job("pledge_deadline_reminders") is not None
    stop_scheduler()


def test_stop_scheduler_does_not_raise_when_not_started():
    scheduler_module.scheduler = None
    stop_scheduler()


async def test_expire_overdue_pledges_job_calls_service():
    mock_service = AsyncMock()
    mock_service.expire_overdue_pledges.return_value = 3

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        await _expire_overdue_pledges_job()

    mock_service.expire_overdue_pledges.assert_awaited_once()


async def test_expire_overdue_pledges_job_logs_when_count_nonzero(caplog):
    mock_service = AsyncMock()
    mock_service.expire_overdue_pledges.return_value = 2

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        import logging
        with caplog.at_level(logging.INFO, logger="src.scheduler"):
            await _expire_overdue_pledges_job()

    assert "2" in caplog.text


async def test_expire_overdue_pledges_job_no_log_when_count_zero(caplog):
    mock_service = AsyncMock()
    mock_service.expire_overdue_pledges.return_value = 0

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        import logging
        with caplog.at_level(logging.INFO, logger="src.scheduler"):
            await _expire_overdue_pledges_job()

    assert "expired" not in caplog.text


async def test_send_deadline_reminders_job_calls_service():
    mock_service = AsyncMock()
    mock_service.send_deadline_reminders.return_value = 4

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        await _send_deadline_reminders_job()

    mock_service.send_deadline_reminders.assert_awaited_once()


async def test_send_deadline_reminders_job_logs_when_count_nonzero(caplog):
    mock_service = AsyncMock()
    mock_service.send_deadline_reminders.return_value = 3

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        import logging
        with caplog.at_level(logging.INFO, logger="src.scheduler"):
            await _send_deadline_reminders_job()

    assert "3" in caplog.text


async def test_send_deadline_reminders_job_no_log_when_count_zero(caplog):
    mock_service = AsyncMock()
    mock_service.send_deadline_reminders.return_value = 0

    with patch("src.scheduler.get_pledge_service", return_value=mock_service):
        import logging
        with caplog.at_level(logging.INFO, logger="src.scheduler"):
            await _send_deadline_reminders_job()

    assert "reminder" not in caplog.text
