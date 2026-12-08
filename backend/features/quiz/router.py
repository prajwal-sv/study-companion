from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.rate_limit import rate_limit
from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.quiz.schemas import AnswerRequest, QuizRequest
from backend.features.quiz.service import check_answer, make_quiz

router = APIRouter()


# POST /api/quiz/generate: make a quiz from the logged-in user's notes
# Making a quiz uses the AI: 5 per minute
@router.post("/generate", dependencies=[Depends(rate_limit("quiz-generate", 5)),
                                        Depends(rate_limit("ai-day", 50, 86400))])
def generate_quiz(data: QuizRequest, user=Depends(get_current_user),
                  db: Session = Depends(get_db)):
    return make_quiz(db, user.id, data.topic, data.difficulty)




# POST /api/quiz/answer: check one answer and update the topic score
# Answering uses no AI: 30 per minute
@router.post("/answer", dependencies=[Depends(rate_limit("quiz-answer", 30))])
def answer_quiz(data: AnswerRequest, user=Depends(get_current_user),
                db: Session = Depends(get_db)):
    return check_answer(db, user.id, data.quiz_id, data.question_id, data.user_answer)