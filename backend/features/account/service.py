# The business logic lives here; routes call these functions
from backend.core.db.models import (
    Deadline,
    Document,
    Quiz,
    QuizAttempt,
    StudyPlan,
    TopicMastery,
)


# Turn all rows of one table that belong to the user into a list of dicts
def rows_of(db, model, user_id, columns):
    rows = db.query(model).filter(model.user_id == user_id).all()
    return [{name: getattr(row, name) for name in columns} for row in rows]


# Collect everything the user owns into one dict
def export_data(db, user):
    return {
        "email": user.email,
        "created_at": user.created_at,
        "documents": rows_of(db, Document, user.id, ["id", "filename", "status", "created_at"]),
        "quizzes": rows_of(db, Quiz, user.id, ["id", "topic", "difficulty", "questions"]),
        "quiz_attempts": rows_of(db, QuizAttempt, user.id,
                                 ["quiz_id", "question_id", "user_answer", "correct", "topic"]),
        "topic_mastery": rows_of(db, TopicMastery, user.id, ["topic", "score"]),
        "deadlines": rows_of(db, Deadline, user.id, ["title", "due_date"]),
        "study_plans": rows_of(db, StudyPlan, user.id, ["date", "tasks", "status"]),
    }