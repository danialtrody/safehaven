import logging
import os
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.services.pledge_service import get_pledge_service

logger = logging.getLogger(__name__)

scheduler: AsyncIOScheduler | None = None


async def _expire_overdue_pledges_job() -> None:
    service = get_pledge_service()
    expired_count = await service.expire_overdue_pledges()
    if expired_count:
        logger.info("Cron: expired %d overdue pledge(s).", expired_count)


async def _send_deadline_reminders_job() -> None:
    days_ahead = int(os.getenv("PLEDGE_REMINDER_DAYS_AHEAD", "2"))
    service = get_pledge_service()
    reminded_count = await service.send_deadline_reminders(days_ahead=days_ahead)
    if reminded_count:
        logger.info("Cron: sent deadline reminders for %d pledge(s).", reminded_count)


def start_scheduler() -> None:
    global scheduler
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        _expire_overdue_pledges_job,
        trigger="cron",
        hour=0,
        minute=0,
        id="expire_overdue_pledges",
        replace_existing=True,
    )
    scheduler.add_job(
        _send_deadline_reminders_job,
        trigger="cron",
        hour=8,
        minute=0,
        id="pledge_deadline_reminders",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started.")


def stop_scheduler() -> None:
    if scheduler is not None:
        scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped.")
