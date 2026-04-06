from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
from app.models.post import (
    GenerateRequest, ModifyRequest, PostRecord, PostStatus,
    ApproveRequest, RejectRequest,
)
from app.core.store import post_store
from app.services.ai_service import generate_post_content, modify_post_with_ai
from app.services.image_service import generate_image
from app.services.instagram_service import post_to_instagram

router = APIRouter()


# ── Generate ─────────────────────────────────────────────────────────────────

@router.post("/generate", response_model=PostRecord, status_code=201)
async def generate_post(req: GenerateRequest):
    """Generate an AI-powered Instagram post and return a preview."""
    try:
        caption, hashtags, image_prompt = generate_post_content(
            topic=req.topic,
            tone=req.tone,
            hashtag_count=req.hashtag_count,
            include_emoji=req.include_emoji,
            generate_image_prompt=req.generate_image_prompt,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {e}")

    image_url = None
    if req.generate_image_prompt and image_prompt:
        try:
            image_url = await generate_image(image_prompt)
        except Exception as e:
            image_url = None  # non-fatal

    record = PostRecord(
        topic=req.topic,
        caption=caption,
        hashtags=hashtags,
        image_prompt=image_prompt,
        image_url=image_url,
        status=PostStatus.PENDING_PREVIEW,
    )
    post_store.create(record)
    return record


# ── List & Get ────────────────────────────────────────────────────────────────

@router.get("/", response_model=list[PostRecord])
async def list_posts():
    return post_store.list_all()


@router.get("/{post_id}", response_model=PostRecord)
async def get_post(post_id: str):
    record = post_store.get(post_id)
    if not record:
        raise HTTPException(status_code=404, detail="Post not found")
    return record


# ── Modify ────────────────────────────────────────────────────────────────────

@router.patch("/{post_id}/modify", response_model=PostRecord)
async def modify_post(post_id: str, req: ModifyRequest):
    """Manually or AI-modify a post before approval."""
    record = post_store.get(post_id)
    if not record:
        raise HTTPException(status_code=404, detail="Post not found")
    if record.status == PostStatus.POSTED:
        raise HTTPException(status_code=400, detail="Cannot modify a posted post")

    update = {"updated_at": datetime.utcnow(), "status": PostStatus.MODIFIED}
    if req.caption is not None:
        update["caption"] = req.caption
    if req.hashtags is not None:
        update["hashtags"] = req.hashtags
    if req.image_prompt is not None:
        update["image_prompt"] = req.image_prompt

    record = post_store.update(post_id, **update)
    return record


@router.post("/{post_id}/ai-modify", response_model=PostRecord)
async def ai_modify_post(post_id: str, instruction: str):
    """Apply a natural-language modification instruction via AI."""
    record = post_store.get(post_id)
    if not record:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        new_caption, new_hashtags = modify_post_with_ai(
            record.caption, record.hashtags, instruction
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI modification failed: {e}")

    record = post_store.update(
        post_id,
        caption=new_caption,
        hashtags=new_hashtags,
        status=PostStatus.MODIFIED,
        updated_at=datetime.utcnow(),
    )
    return record


# ── Approve ───────────────────────────────────────────────────────────────────

@router.post("/{post_id}/approve", response_model=PostRecord)
async def approve_post(post_id: str, background_tasks: BackgroundTasks):
    """Approve a post — this triggers posting to Instagram in the background."""
    record = post_store.get(post_id)
    if not record:
        raise HTTPException(status_code=404, detail="Post not found")
    if record.status == PostStatus.POSTED:
        raise HTTPException(status_code=400, detail="Already posted")
    if record.status == PostStatus.REJECTED:
        raise HTTPException(status_code=400, detail="Post was rejected — regenerate")

    post_store.update(post_id, status=PostStatus.APPROVED, updated_at=datetime.utcnow())
    background_tasks.add_task(_publish_post, post_id)
    return post_store.get(post_id)


async def _publish_post(post_id: str):
    record = post_store.get(post_id)
    if not record:
        return
    try:
        image_url = record.image_url or "https://via.placeholder.com/1080"
        insta_id = await post_to_instagram(image_url, record.full_caption)
        post_store.update(
            post_id,
            status=PostStatus.POSTED,
            instagram_post_id=insta_id,
            posted_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
    except Exception as e:
        post_store.update(
            post_id,
            status=PostStatus.FAILED,
            rejection_reason=str(e),
            updated_at=datetime.utcnow(),
        )


# ── Reject ────────────────────────────────────────────────────────────────────

@router.post("/{post_id}/reject", response_model=PostRecord)
async def reject_post(post_id: str, req: RejectRequest):
    record = post_store.get(post_id)
    if not record:
        raise HTTPException(status_code=404, detail="Post not found")
    record = post_store.update(
        post_id,
        status=PostStatus.REJECTED,
        rejection_reason=req.reason,
        updated_at=datetime.utcnow(),
    )
    return record


# ── Delete ────────────────────────────────────────────────────────────────────

@router.delete("/{post_id}", status_code=204)
async def delete_post(post_id: str):
    if not post_store.delete(post_id):
        raise HTTPException(status_code=404, detail="Post not found")
