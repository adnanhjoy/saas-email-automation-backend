import time
from collections import defaultdict
from threading import Lock

from core.config import settings
from core.exceptions import RateLimitException


class InMemoryRateLimiter:
    def __init__(self):
        self._buckets: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

    def check(self, key: str, max_requests: int | None = None, window: int = 60) -> None:
        max_requests = max_requests or settings.RATE_LIMIT_PER_MINUTE
        now = time.time()
        with self._lock:
            self._buckets[key] = [t for t in self._buckets[key] if now - t < window]
            if len(self._buckets[key]) >= max_requests:
                raise RateLimitException()
            self._buckets[key].append(now)


rate_limiter = InMemoryRateLimiter()
