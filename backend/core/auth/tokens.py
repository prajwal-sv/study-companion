from datetime import datetime, timedelta, timezone

import jwt

from backend.core.config import get_setting


# Make a signed token that holds the user id and expires in 60 minutes
def create_token(user_id):
    expires = datetime.now(timezone.utc) + timedelta(minutes=60)
    data = {"sub": str(user_id), "exp": expires}
    return jwt.encode(data, get_setting("JWT_SECRET"), algorithm="HS256")


# Read a token and return the user id; return None if it is fake or expired
def read_token(token):
    try:
        data = jwt.decode(token, get_setting("JWT_SECRET"), algorithms=["HS256"])
        return int(data["sub"])
    except jwt.PyJWTError:
        return None