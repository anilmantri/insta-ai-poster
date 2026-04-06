"""
Optional image generation using Stability AI.
Falls back to a placeholder image if API key is not configured.
"""
import base64
import httpx
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

STABILITY_URL = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"

PLACEHOLDER_IMAGE = (
    "https://images.unsplash.com/photo-1611162617213-7d7a39e9b1d7"
    "?w=1080&h=1080&fit=crop&auto=format"
)


async def generate_image(prompt: str) -> str:
    """
    Generate image from prompt. Returns a publicly accessible image URL.
    If Stability API key is not set, returns a placeholder.
    """
    if not settings.STABILITY_API_KEY:
        logger.warning("STABILITY_API_KEY not set — using placeholder image.")
        return PLACEHOLDER_IMAGE

    headers = {
        "Authorization": f"Bearer {settings.STABILITY_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    body = {
        "text_prompts": [
            {"text": prompt, "weight": 1.0},
            {"text": "blurry, low quality, text, watermark", "weight": -1.0},
        ],
        "cfg_scale": 7,
        "height": 1024,
        "width": 1024,
        "steps": 30,
        "samples": 1,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(STABILITY_URL, headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()

    # Stability returns base64; Instagram needs a public URL.
    # For production, upload to S3 / Cloudinary / etc.
    # Here we return a data URI suitable for preview only.
    b64 = data["artifacts"][0]["base64"]
    data_uri = f"data:image/png;base64,{b64}"
    logger.info("Image generated via Stability AI")
    return data_uri
