from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

logger = logging.getLogger(__name__)


class PostScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    @property
    def running(self):
        return self.scheduler.running

    def start(self):
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler started")

    def shutdown(self):
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")

    def add_job(self, job_id: str, func, cron_expr: str, timezone: str, kwargs: dict = None):
        """Add or replace a cron job."""
        parts = cron_expr.split()
        if len(parts) != 5:
            raise ValueError("cron_expr must be 5-part cron string e.g. '0 9 * * *'")

        minute, hour, day, month, day_of_week = parts
        trigger = CronTrigger(
            minute=minute, hour=hour, day=day,
            month=month, day_of_week=day_of_week,
            timezone=timezone,
        )
        self.scheduler.add_job(
            func,
            trigger=trigger,
            id=job_id,
            replace_existing=True,
            kwargs=kwargs or {},
        )
        logger.info(f"Job '{job_id}' scheduled with cron '{cron_expr}' tz='{timezone}'")

    def remove_job(self, job_id: str):
        try:
            self.scheduler.remove_job(job_id)
            logger.info(f"Job '{job_id}' removed")
        except Exception:
            pass

    def list_jobs(self):
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "next_run": str(job.next_run_time),
                "trigger": str(job.trigger),
            })
        return jobs


post_scheduler = PostScheduler()
