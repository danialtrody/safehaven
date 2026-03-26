import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.services.pledge_service import get_pledge_service

logger = logging.getLogger(__name__)

scheduler: AsyncIOScheduler | None = None


async def _expire_overdue_pledges_job() -> None:
    service = get_pledge_service()
    expired_count = await service.expire_overdue_pledges()
    if expired_count:
        logger.info("Cron: expired %d overdue pledge(s).", expired_count)


def start_scheduler() -> None:
    # Schedules expire_overdue_pledges to run once a day at midnight (00:00) using a cron trigger.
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
    scheduler.start()
    logger.info("Scheduler started.")


def stop_scheduler() -> None:
    if scheduler is not None:
        scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped.")
