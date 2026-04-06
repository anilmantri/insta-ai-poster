import httpx
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

GRAPH_BASE = "https://graph.facebook.com/v19.0"


async def upload_image_and_get_container(image_url: str, caption: str) -> str:
    """
    Step 1: Create a media container on Instagram.
    Returns container_id.
    """
    url = f"{GRAPH_BASE}/{settings.INSTAGRAM_BUSINESS_ACCOUNT_ID}/media"
    params = {
        "image_url": image_url,
        "caption": caption,
        "access_token": settings.INSTAGRAM_ACCESS_TOKEN,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, params=params)
        resp.raise_for_status()
        data = resp.json()
        if "id" not in data:
            raise ValueError(f"Instagram API error: {data}")
        return data["id"]


async def publish_container(container_id: str) -> str:
    """
    Step 2: Publish the container.
    Returns instagram_media_id.
    """
    url = f"{GRAPH_BASE}/{settings.INSTAGRAM_BUSINESS_ACCOUNT_ID}/media_publish"
    params = {
        "creation_id": container_id,
        "access_token": settings.INSTAGRAM_ACCESS_TOKEN,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, params=params)
        resp.raise_for_status()
        data = resp.json()
        if "id" not in data:
            raise ValueError(f"Instagram publish error: {data}")
        return data["id"]


async def post_to_instagram(image_url: str, caption: str) -> str:
    """
    Full two-step Instagram posting flow.
    Returns the published post ID.
    """
    if not settings.INSTAGRAM_ACCESS_TOKEN or not settings.INSTAGRAM_BUSINESS_ACCOUNT_ID:
        raise ValueError(
            "INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_BUSINESS_ACCOUNT_ID must be set in .env"
        )

    logger.info(f"Posting to Instagram: {caption[:60]}...")
    container_id = await upload_image_and_get_container(image_url, caption)
    post_id = await publish_container(container_id)
    logger.info(f"Successfully posted to Instagram. Post ID: {post_id}")
    return post_id
