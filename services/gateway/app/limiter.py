import redis.asyncio as redis
from app.config import settings

r = redis.from_url(settings.redis_url)

async def is_rate_limited(api_key: str, limit: int) -> dict:
    """
    Returns whether request is allowed.
    Uses Redis sliding window counter.
    """
    key = f"ratelimit:{api_key}"
    current = await r.incr(key)

    # Set expiry on first request
    if current == 1:
        await r.expire(key, 60)  # reset every 60 seconds

    remaining = max(0, limit - current)
    allowed = current <= limit

    return {
        "allowed": allowed,
        "current": current,
        "limit": limit,
        "remaining": remaining
    }