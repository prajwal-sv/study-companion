from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.rate_limit import rate_limit
from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.planner.schemas import DeadlineRequest, PlanData
from backend.features.planner.service import add_deadline, make_proposal, save_plan

router = APIRouter()


# POST /api/planner/deadlines: save a deadline for the logged-in user
@router.post("/deadlines")
def create_deadline(data: DeadlineRequest, user=Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return add_deadline(db, user.id, data.title, data.due_date)



# GET /api/planner/proposal: the agent proposes a plan (nothing is saved)
# The agent makes several AI calls per plan: 3 per minute
@router.get("/proposal", dependencies=[Depends(rate_limit("planner", 3)),
                                       Depends(rate_limit("ai-day", 50, 86400))])
def proposal(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return make_proposal(db, user.id)


# POST /api/planner/approve: save the plan the user approved
@router.post("/approve")
def approve(data: PlanData, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return save_plan(db, user.id, data.tasks)