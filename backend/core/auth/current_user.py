from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from backend.core.auth.tokens import read_token
from backend.core.db.database import get_db
from backend.core.db.models import User


# Reads the "Authorization: Bearer <token>" header (also adds an Authorize button in /docs)
bearer = HTTPBearer()

# Turns the token into a User row; raises 401 if the token is bad or the user is gone
def get_current_user(credentials=Depends(bearer), db: Session = Depends(get_db)):
    user_id = read_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user