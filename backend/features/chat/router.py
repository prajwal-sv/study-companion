from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.chat.service import answer_question

router = APIRouter()


# The request body: just the question text
class Question(BaseModel):
    question: str


# POST /api/chat/ask: answer a question from the logged-in user's notes
@router.post("/ask")
def ask(data: Question, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return answer_question(db, user.id, data.question)