import json
import os

from fastapi import HTTPException

from backend.core.db.database import SessionLocal
from backend.core.db.models import StudyPlan
from backend.features.planner.service import make_proposal

# The eval user (same variable as hit_rate.py)
USER_ID = int(os.getenv("EVAL_USER_ID", "9"))
RUNS = 1
TOOLS = {"get_weak_topics", "get_deadlines", "search_notes", "create_schedule"}

db = SessionLocal()

# Count the saved plans, so we can prove that a proposal saves nothing
def count_plans():
    return db.query(StudyPlan).filter(StudyPlan.user_id == USER_ID).count()

# Check the list of tool names the agent used
def steps_ok(steps):
    if not steps or steps[-1] != "create_schedule" or not set(steps) <= TOOLS:
        return False
    before = steps[:-1]
    return "get_weak_topics" in before and "get_deadlines" in before

# Run the agent several times and count the good runs
good = 0
for run in range(RUNS):
    plans_before = count_plans()
    try:
        steps = make_proposal(db, USER_ID)["steps"]
    except HTTPException as error:
        print("FAIL: run", run + 1, "-", error.detail)
        continue
    if not steps_ok(steps):
        print("FAIL: run", run + 1, "- bad steps:", steps)
    elif count_plans() != plans_before:
        print("FAIL: run", run + 1, "- a plan was saved without approval")
    else:
        good += 1
        print("OK: run", run + 1, "-", steps)

db.close()

# Print the result and save it without erasing other metrics
rate = good / RUNS
print(f"Planner tool use: {good}/{RUNS} = {rate:.0%}")
try:
    results = json.load(open("evals/results.json"))
except FileNotFoundError:
    results = {}
results["planner_tool_use"] = rate
json.dump(results, open("evals/results.json", "w"), indent=2)