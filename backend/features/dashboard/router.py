from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.dashboard.service import get_mastery, get_streak

router = APIRouter()


# GET /api/dashboard/mastery: topic scores and the streak of the logged-in user
@router.get("/mastery")
def mastery(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return {"topics": get_mastery(db, user.id), "streak": get_streak(db, user.id)}