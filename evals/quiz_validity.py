import json
import os
import sys

from backend.core.db.database import SessionLocal
from backend.core.llm_gateway.gateway import generate
from backend.features.quiz.service import (
    build_quiz_prompt,
    find_topic_chunks,
    parse_quiz,
)

# The eval user (same variable as hit_rate.py)
USER_ID = int(os.getenv("EVAL_USER_ID", "9"))
TOPICS = ["random forest"]
LEVELS = ["easy"]

db = SessionLocal()

# For each topic and level: ask once (no retry) and check if the JSON is valid
valid = 0
total = 0
for topic in TOPICS:
    chunks = find_topic_chunks(db, USER_ID, topic)
    if not chunks:
        print("SKIP (no notes):", topic)
        continue
    for level in LEVELS:
        total += 1
        try:
            parse_quiz(generate(build_quiz_prompt(topic, level, chunks), feature="eval"))
            valid += 1
        except ValueError as error:
            print("INVALID:", topic, level, "-", error)

db.close()

# Nothing was tested: fail loudly, so CI turns red
if total == 0:
    print("No topic had notes, so nothing was tested")
    sys.exit(1)

# Print the result and save it without erasing other metrics
rate = valid / total
print(f"Quiz validity: {valid}/{total} = {rate:.0%}")
try:
    results = json.load(open("evals/results.json"))
except FileNotFoundError:
    results = {}
results["quiz_validity"] = rate
json.dump(results, open("evals/results.json", "w"), indent=2)