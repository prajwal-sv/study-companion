from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.db.database import Base

class User(Base):
    __tablename__ = "user"

    id = Column(Integer , primary_key = True)

    email = Column(String , unique = True)

    password_hash = Column(String)
    created_at = Column(DateTime, server_default=func.now())