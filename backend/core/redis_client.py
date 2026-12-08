import redis

from backend.core.config import get_setting

# One shared connection, created the first time it is needed
_client = None


# Returns the Redis connection (text in, text out)
def get_redis():
    global _client
    if _client is None:
        _client = redis.Redis.from_url(get_setting("REDIS_URL"), decode_responses=True)
    return _client