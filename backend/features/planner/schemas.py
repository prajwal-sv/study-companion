from datetime import date

from pydantic import BaseModel


# Request body for POST /api/planner/deadlines
class DeadlineRequest(BaseModel):
    title: str
    due_date: date



# One task of the plan
class Task(BaseModel):
    day: date
    topic: str
    task: str


# A whole plan: used for the AI's schedule and for the approve request body
class PlanData(BaseModel):
    tasks: list[Task]