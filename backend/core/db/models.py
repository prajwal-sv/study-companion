from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)

from backend.core.db.database import Base


# The users table: one row per user (SQLAlchemy needs a class here)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    password_hash = Column(String)  # we store a hash, never the real password
    created_at = Column(DateTime, server_default=func.now())


# The llm_usage table: one row per AI call, for tracking cost and speed
class LlmUsage(Base):
    __tablename__ = "llm_usage"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    feature = Column(String)
    model = Column(String)
    tokens_in = Column(Integer)
    tokens_out = Column(Integer)
    cost = Column(Float)
    latency_ms = Column(Integer)

# The documents table: one row per uploaded file
class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    type = Column(String)  # "pdf" for now
    status = Column(String, default="queued")  # queued, parsing, ready, failed
    storage_url = Column(String)  # where the saved file lives
    created_at = Column(DateTime, server_default=func.now())

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    user_id = Column(Integer, ForeignKey("users.id"))  # every chunk is owned by a user
    text = Column(Text)
    page = Column(Integer)
    embedding = Column(Vector(3072))




# The quizzes table: one row per generated quiz (questions stored as JSON)
class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    topic = Column(String)
    difficulty = Column(String)  # easy, medium, hard
    questions = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())


# The quiz_attempts table: one row per answered question
class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quiz_id = Column(Integer, ForeignKey("quizzes.id"))
    question_id = Column(Integer)  # position of the question inside the quiz
    user_answer = Column(String)
    correct = Column(Boolean)
    topic = Column(String)
    created_at = Column(DateTime, server_default=func.now())


# The topic_mastery table: one score (0 to 1) per user and topic
class TopicMastery(Base):
    __tablename__ = "topic_mastery"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    topic = Column(String)
    score = Column(Float)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())




# The deadlines table: exams or tasks with a due date
class Deadline(Base):
    __tablename__ = "deadlines"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String)
    due_date = Column(Date)


# The study_plans table: a plan (tasks stored as JSON) saved after the user approves it
class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date)
    tasks = Column(JSON)
    status = Column(String, default="approved")
    created_at = Column(DateTime, server_default=func.now())