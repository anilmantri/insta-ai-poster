"""
AI service using Google Gemini (latest API).
"""

from google import genai
import json
import re
from typing import Tuple, List, Optional
from app.core.config import settings

# Create client
client = genai.Client(api_key=settings.GEMINI_API_KEY)


def _clean_json(raw: str) -> str:
    """Strip markdown code fences if the model adds them."""
    raw = raw.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"^```\s*", "", raw)
    raw = re.sub(r"```$", "", raw)
    return raw.strip()


def generate_post_content(
        topic: str,
        tone: str = "engaging",
        hashtag_count: int = 10,
        include_emoji: bool = True,
        generate_image_prompt: bool = True,
) -> Tuple[str, List[str], Optional[str]]:

    emoji_instruction = (
        "Include relevant emojis naturally in the caption."
        if include_emoji
        else "Do not use emojis."
    )

    image_prompt_instruction = (
        'Also fill the "image_prompt" key with a vivid Stable Diffusion prompt.'
        if generate_image_prompt
        else 'Set "image_prompt" to null.'
    )

    prompt = f"""Create an Instagram post about: "{topic}"

Tone: {tone}
{emoji_instruction}

Respond ONLY with this JSON:
{{
  "caption": "<compelling caption, 150-300 chars>",
  "hashtags": ["tag1", "tag2", ... ({hashtag_count} total)],
  "image_prompt": "<prompt or null>"
}}

{image_prompt_instruction}
"""

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )

    raw = _clean_json(response.text)

    data = json.loads(raw)

    return (
        data.get("caption", ""),
        data.get("hashtags", []),
        data.get("image_prompt"),
    )


def modify_post_with_ai(
        original_caption: str,
        original_hashtags: List[str],
        modification_instruction: str,
) -> Tuple[str, List[str]]:

    prompt = f"""Modify this Instagram post.

Caption: {original_caption}
Hashtags: {", ".join(original_hashtags)}

Instruction: {modification_instruction}

Respond ONLY with JSON:
{{
  "caption": "<modified>",
  "hashtags": ["tag1", "tag2"]
}}
"""

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )

    raw = _clean_json(response.text)

    data = json.loads(raw)

    return (
        data.get("caption", original_caption),
        data.get("hashtags", original_hashtags),
    )