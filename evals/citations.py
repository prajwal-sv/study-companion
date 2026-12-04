import json
import os

from backend.core.db.database import SessionLocal
from backend.core.db.models import Document
from backend.features.chat.service import find_chunks, make_citations
from evals.load_questions import load_questions

# Put your user id here
USER_ID = int(os.getenv("EVAL_USER_ID", "9"))

# Load the questions and open a database session
questions = load_questions()
db = SessionLocal()

# Make a lookup: document id -> file name
names = {}
for doc in db.query(Document).filter(Document.user_id == USER_ID):
    names[doc.id] = doc.filename

# For each question, check if the expected file and page are in the citations
correct = 0
for q in questions:
    citations = make_citations(find_chunks(db, USER_ID, q["question"]))
    pairs = [(names.get(c["document_id"]), c["page"]) for c in citations]
    if (q["file"], q["page"]) in pairs:
        correct += 1
    else:
        print("WRONG:", q["question"])

db.close()

# Print the result and save it without erasing other metrics
rate = correct / len(questions)
print(f"Citation correctness: {correct}/{len(questions)} = {rate:.0%}")
try:
    results = json.load(open("evals/results.json"))
except FileNotFoundError:
    results = {}
results["citation_correctness"] = rate
json.dump(results, open("evals/results.json", "w"), indent=2)