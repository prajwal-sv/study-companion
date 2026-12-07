from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.planner.schemas import DeadlineRequest
from backend.features.planner.service import add_deadline

router = APIRouter()


# POST /api/planner/deadlines: save a deadline for the logged-in user
@router.post("/deadlines")
def create_deadline(data: DeadlineRequest, user=Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return add_deadline(db, user.id, data.title, data.due_date)