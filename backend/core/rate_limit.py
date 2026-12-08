from fastapi import Depends, HTTPException

from backend.core.auth.current_user import get_current_user
from backend.core.redis_client import get_redis


# Makes a check that allows `limit` requests per user in `seconds` seconds
def rate_limit(name, limit, seconds=60):
    def check(user=Depends(get_current_user)):
        r = get_redis()
        key = f"rate:{name}:{user.id}"

        # Count this request; the first one starts the timer
        count = r.incr(key)
        if count == 1:
            r.expire(key, seconds)

        # Too many requests in this time window
        if count > limit:
            raise HTTPException(status_code=429, detail="Too many requests, try again soon")

    return check