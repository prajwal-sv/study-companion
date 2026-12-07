from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.quiz.schemas import AnswerRequest, QuizRequest
from backend.features.quiz.service import check_answer, make_quiz

router = APIRouter()


# POST /api/quiz/generate: make a quiz from the logged-in user's notes
@router.post("/generate")
def generate_quiz(data: QuizRequest, user=Depends(get_current_user),
                  db: Session = Depends(get_db)):
    return make_quiz(db, user.id, data.topic, data.difficulty)




# POST /api/quiz/answer: check one answer and update the topic score
@router.post("/answer")
def answer_quiz(data: AnswerRequest, user=Depends(get_current_user),
                db: Session = Depends(get_db)):
    return check_answer(db, user.id, data.quiz_id, data.question_id, data.user_answer)