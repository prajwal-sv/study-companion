from typing import Literal

from pydantic import BaseModel


# One question written by the AI (the AI must return exactly these fields)
class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    answer: str  # must be one of the options
    explanation: str
    source_page: int


# The whole AI reply: a list of questions
class QuizData(BaseModel):
    questions: list[QuizQuestion]


# Request body for POST /api/quiz/generate
class QuizRequest(BaseModel):
    topic: str
    difficulty: Literal["easy", "medium", "hard"] = "easy"



# Request body for POST /api/quiz/answer
class AnswerRequest(BaseModel):
    quiz_id: int
    question_id: int
    user_answer: str