from typing import Dict, Optional
from app.models.post import PostRecord
import uuid


class PostStore:
    def __init__(self):
        self._store: Dict[str, PostRecord] = {}

    def create(self, record: PostRecord) -> PostRecord:
        self._store[record.id] = record
        return record

    def get(self, post_id: str) -> Optional[PostRecord]:
        return self._store.get(post_id)

    def update(self, post_id: str, **kwargs) -> Optional[PostRecord]:
        record = self._store.get(post_id)
        if not record:
            return None
        updated = record.model_copy(update=kwargs)
        self._store[post_id] = updated
        return updated

    def list_all(self):
        return list(self._store.values())

    def delete(self, post_id: str) -> bool:
        if post_id in self._store:
            del self._store[post_id]
            return True
        return False


post_store = PostStore()
