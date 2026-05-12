import json
from typing import Any, Optional
from redis.asyncio import Redis as AsyncRedis
from core.config import settings

redis_client: AsyncRedis | None = None


async def init_redis() -> AsyncRedis:
    global redis_client
    redis_client = AsyncRedis.from_url(settings.REDIS_URL, decode_responses=True)
    return redis_client


async def close_redis():
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


def get_redis() -> AsyncRedis:
    if redis_client is None:
        raise RuntimeError("Redis not initialized")
    return redis_client


async def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    r = get_redis()
    if isinstance(value, (dict, list)):
        value = json.dumps(value)
    await r.setex(key, ttl, value)


async def cache_get(key: str) -> Optional[str]:
    r = get_redis()
    return await r.get(key)


async def cache_delete(key: str) -> None:
    r = get_redis()
    await r.delete(key)


async def store_otp(email: str, otp: str, ttl: int = 600) -> None:
    await cache_set(f"otp:{email}", otp, ttl)


async def verify_otp(email: str, otp: str) -> bool:
    stored = await cache_get(f"otp:{email}")
    if stored and stored == otp:
        await cache_delete(f"otp:{email}")
        return True
    return False


async def store_session_state(session_id: int, state: dict, ttl: int = 3600) -> None:
    await cache_set(f"session:{session_id}", state, ttl)


async def get_session_state(session_id: int) -> Optional[dict]:
    data = await cache_get(f"session:{session_id}")
    if data:
        return json.loads(data)
    return None


async def check_rate_limit(key: str, max_requests: int = 60, window: int = 60) -> bool:
    r = get_redis()
    current = await r.incr(f"ratelimit:{key}")
    if current == 1:
        await r.expire(f"ratelimit:{key}", window)
    return current <= max_requests
