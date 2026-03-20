import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

_scheduler = AsyncIOScheduler(timezone="Asia/Seoul")


def start_scheduler() -> None:
    from database import get_db
    from services.collector import run_all

    async def _job():
        db = get_db()
        logger.info("Scheduled collection started")
        result = await run_all(db)
        logger.info("Scheduled collection done: %s", result)

    _scheduler.add_job(_job, CronTrigger(day_of_week="mon", hour=9), id="weekly_collect", replace_existing=True)
    _scheduler.start()
    logger.info("Scheduler started")


def stop_scheduler() -> None:
    if _scheduler.running:
        _scheduler.shutdown()
        logger.info("Scheduler stopped")
