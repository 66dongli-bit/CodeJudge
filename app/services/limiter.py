import time

import redis

from app.core.config import get_settings


class SubmissionRateLimiter:
    def __init__(self) -> None:
        settings = get_settings()
        self.limit = settings.submission_rate_limit
        self.window = settings.submission_rate_window_seconds
        self.redis_url = settings.redis_url

    def allow(self, user_id: int) -> bool:
        try:
            client = redis.Redis.from_url(
                self.redis_url,
                decode_responses=True,
                socket_connect_timeout=0.2,
                socket_timeout=0.2,
            )
            key = f"rate_limit:submission:{user_id}"
            now = time.time()
            window_start = now - self.window

            pipe = client.pipeline()
            pipe.zremrangebyscore(key, 0, window_start)
            pipe.zadd(key, {str(now): now})
            pipe.zcard(key)
            pipe.expire(key, self.window)
            _, _, count, _ = pipe.execute()
            return int(count) <= self.limit
        except redis.RedisError:
            return True


submission_rate_limiter = SubmissionRateLimiter()
