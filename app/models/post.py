from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime
import uuid


class PostStatus(str, Enum):
    PENDING_PREVIEW = "pending_preview"
    APPROVED = "approved"
    MODIFIED = "modified"
    REJECTED = "rejected"
    POSTED = "posted"
    FAILED = "failed"


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=300, description="Topic for the Instagram post")
    tone: Optional[str] = Field("engaging", description="Tone: engaging, professional, funny, inspirational")
    hashtag_count: Optional[int] = Field(10, ge=1, le=30)
    include_emoji: Optional[bool] = True
    generate_image_prompt: Optional[bool] = True


class ModifyRequest(BaseModel):
    caption: Optional[str] = None
    hashtags: Optional[List[str]] = None
    image_prompt: Optional[str] = None


class ApproveRequest(BaseModel):
    post_id: str


class RejectRequest(BaseModel):
    post_id: str
    reason: Optional[str] = None


class SchedulerJobRequest(BaseModel):
    topic: str
    cron_expr: str = Field("0 9 * * *", description="5-part cron expression")
    timezone: str = Field("Asia/Kolkata")
    tone: Optional[str] = "engaging"
    hashtag_count: Optional[int] = 10
    auto_post: bool = Field(False, description="Post automatically without approval")


class PostRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    topic: str
    caption: str
    hashtags: List[str]
    image_prompt: Optional[str] = None
    image_url: Optional[str] = None
    status: PostStatus = PostStatus.PENDING_PREVIEW
    instagram_post_id: Optional[str] = None
    rejection_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    posted_at: Optional[datetime] = None

    @property
    def full_caption(self) -> str:
        hashtag_str = " ".join(f"#{h.lstrip('#')}" for h in self.hashtags)
        return f"{self.caption}\n\n{hashtag_str}"
