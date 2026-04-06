from fastapi import APIRouter, HTTPException
from app.models.post import SchedulerJobRequest
from app.core.scheduler import post_scheduler
from app.core.config import settings
from app.services.ai_service import generate_post_content
from app.services.image_service import generate_image
from app.services.instagram_service import post_to_instagram
from app.core.store import post_store
from app.models.post import PostRecord, PostStatus
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


async def _scheduled_post_job(topic: str, tone: str, hashtag_count: int, auto_post: bool):
    """Job function executed by the scheduler."""
    logger.info(f"Scheduled job running for topic: {topic}")
    try:
        caption, hashtags, image_prompt = generate_post_content(
            topic=topic, tone=tone, hashtag_count=hashtag_count
        )
        image_url = None
        if image_prompt:
            try:
                image_url = await generate_image(image_prompt)
            except Exception:
                pass

        record = PostRecord(
            topic=topic,
            caption=caption,
            hashtags=hashtags,
            image_prompt=image_prompt,
            image_url=image_url,
            status=PostStatus.PENDING_PREVIEW,
        )
        post_store.create(record)
        logger.info(f"Scheduled post created: {record.id}")

        if auto_post:
            try:
                insta_id = await post_to_instagram(
                    image_url or "https://via.placeholder.com/1080",
                    record.full_caption,
                )
                post_store.update(
                    record.id,
                    status=PostStatus.POSTED,
                    instagram_post_id=insta_id,
                    posted_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
                logger.info(f"Auto-posted to Instagram: {insta_id}")
            except Exception as e:
                post_store.update(
                    record.id,
                    status=PostStatus.FAILED,
                    rejection_reason=str(e),
                    updated_at=datetime.utcnow(),
                )
    except Exception as e:
        logger.error(f"Scheduled job failed: {e}")


@router.post("/jobs", status_code=201)
async def create_job(req: SchedulerJobRequest):
    """Schedule a recurring Instagram post job."""
    if not post_scheduler.running:
        post_scheduler.start()

    job_id = f"post_job_{req.topic[:20].replace(' ', '_')}"
    try:
        post_scheduler.add_job(
            job_id=job_id,
            func=_scheduled_post_job,
            cron_expr=req.cron_expr,
            timezone=req.timezone,
            kwargs={
                "topic": req.topic,
                "tone": req.tone,
                "hashtag_count": req.hashtag_count,
                "auto_post": req.auto_post,
            },
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "message": f"Job '{job_id}' scheduled",
        "job_id": job_id,
        "cron": req.cron_expr,
        "timezone": req.timezone,
        "auto_post": req.auto_post,
    }


@router.get("/jobs")
async def list_jobs():
    """List all scheduled jobs."""
    return {"jobs": post_scheduler.list_jobs(), "scheduler_running": post_scheduler.running}


@router.delete("/jobs/{job_id}", status_code=204)
async def delete_job(job_id: str):
    """Remove a scheduled job."""
    post_scheduler.remove_job(job_id)


@router.post("/start")
async def start_scheduler():
    post_scheduler.start()
    return {"status": "started"}


@router.post("/stop")
async def stop_scheduler():
    post_scheduler.shutdown()
    return {"status": "stopped"}
