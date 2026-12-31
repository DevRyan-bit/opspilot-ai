import time

import redis

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("opspilot.ratelimit")


class FailureLimiter:
    """Counts failures per key in a fixed window. Uses Redis, or this process's memory if Redis is down."""

    def __init__(self, url: str, limit: int, window: int) -> None:
        self.limit = limit
        self.window = window
        self._redis = redis.Redis.from_url(url, socket_connect_timeout=0.5, socket_timeout=0.5)
        self._memory: dict[str, tuple[int, float]] = {}

    def _local(self, key: str) -> int:
        count, expires = self._memory.get(key, (0, 0.0))
        return count if expires > time.monotonic() else 0

    def blocked(self, key: str) -> bool:
        count = self._local(key)
        try:
            count = max(count, int(self._redis.get(f"login-fail:{key}") or 0))
        except redis.RedisError as exc:
            logger.warning("ratelimit.redis_unavailable", error=str(exc))
        return count >= self.limit

    def record_failure(self, key: str) -> None:
        name = f"login-fail:{key}"
        try:
            pipe = self._redis.pipeline()
            pipe.set(name, 0, ex=self.window, nx=True)
            pipe.incr(name)
            pipe.execute()
        except redis.RedisError:
            now = time.monotonic()
            self._memory = {k: v for k, v in self._memory.items() if v[1] > now}
            count, expires = self._memory.get(key, (0, now + self.window))
            self._memory[key] = (count + 1, expires)

    def reset(self, key: str) -> None:
        self._memory.pop(key, None)
        try:
            self._redis.delete(f"login-fail:{key}")
        except redis.RedisError as exc:
            logger.warning("ratelimit.redis_unavailable", error=str(exc))


login_limiter = FailureLimiter(settings.REDIS_URL, settings.LOGIN_MAX_FAILURES, settings.LOGIN_WINDOW_SECONDS)
