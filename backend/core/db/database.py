from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.core.config import get_setting


# The engine is the connection to Postgres, using DATABASE_URL from .env
engine = create_engine(get_setting("DATABASE_URL"))

# A factory that makes database sessions (one session = one conversation with the DB)
SessionLocal = sessionmaker(bind=engine)

# Base class that all tables inherit from
class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try :
        yield db
    finally:
        db.close()