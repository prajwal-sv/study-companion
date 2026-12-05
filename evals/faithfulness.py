import json
import os
import time

from backend.core.db.database import SessionLocal
from backend.core.llm_gateway.gateway import generate
from backend.features.chat.service import build_prompt, find_chunks
from evals.load_questions import load_questions

# Put your user id here
USER_ID = int(os.getenv("EVAL_USER_ID", "9"))

# Load the questions and open a database session
questions = load_questions()
db = SessionLocal()

answered = 0
faithful = 0
for q in questions:
    chunks = find_chunks(db, USER_ID, q["question"])
    # Skip questions where chat would say "not found" (nothing to judge)
    if not chunks:
        print("SKIP (no sources):", q["question"])
        continue

    # Get the answer the same way chat does
    answer = generate(build_prompt(q["question"], chunks), feature="eval")
    time.sleep(2)

    # Ask the AI judge for a strict YES or NO
        # Show the judge the sources the same way chat does, with page labels
    sources = "\n\n".join(f"[page {c['page']}] {c['text']}" for c in chunks)
    judge_prompt = (
        "You are a strict checker. Reply with only YES or NO.\n"
        "Is every fact in the ANSWER supported by the SOURCES?\n\n"
        f"SOURCES:\n{sources}\n\nANSWER:\n{answer}"
    )
    verdict = generate(judge_prompt, feature="eval")
    time.sleep(2)

    answered += 1
    if verdict.strip().upper().startswith("YES"):
        faithful += 1
    else:
        print("NOT FAITHFUL:", q["question"])
        print("  ANSWER:", answer[:300])
        print("  VERDICT:", verdict[:200])
db.close()

# Print the result and save it without erasing other metrics
rate = faithful / answered
print(f"Faithfulness: {faithful}/{answered} = {rate:.0%}")
try:
    results = json.load(open("evals/results.json"))
except FileNotFoundError:
    results = {}
results["faithfulness"] = rate
json.dump(results, open("evals/results.json", "w"), indent=2)