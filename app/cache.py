from time import time
from typing import Any

class SimpleTTLCache:
    """Small in-memory TTL cache for board/task reads.

    It is intentionally simple because the assignment asks for application-level
    caching without adding distributed infrastructure such as Redis.
    """

    def __init__(self, ttl_seconds: int = 30):
        self.ttl_seconds = ttl_seconds
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str):
        item = self._store.get(key)
        if not item:
            return None
        expires_at, value = item
        if expires_at < time():
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any):
        self._store[key] = (time() + self.ttl_seconds, value)

    def invalidate_prefix(self, prefix: str):
        for key in list(self._store.keys()):
            if key.startswith(prefix):
                self._store.pop(key, None)
