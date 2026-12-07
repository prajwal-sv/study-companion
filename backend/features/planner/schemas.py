from datetime import date

from pydantic import BaseModel


# Request body for POST /api/planner/deadlines
class DeadlineRequest(BaseModel):
    title: str
    due_date: date