import json
import os

from backend.core.db.database import SessionLocal
from backend.core.db.models import Document
from backend.core.llm_gateway.embeddings import embed_texts
from backend.core.retrieval.search import search_chunks
from evals.load_questions import load_questions

# Put your user id here (from the psql check)
USER_ID = int(os.getenv("EVAL_USER_ID", "9"))
# How many chunks to look at for each question
K = 4

# Load the questions from the dataset file
questions = load_questions()

# Turn all questions into vectors (lists of numbers)
vectors = embed_texts([q["question"] for q in questions])

# Open a database session
db = SessionLocal()

# Make a lookup: document id -> file name (only this user's documents)
names = {}
for doc in db.query(Document).filter(Document.user_id == USER_ID):
    names[doc.id] = doc.filename

# For each question, check if one of the top chunks has the right file and page
hits = 0
for i in range(len(questions)):
    q = questions[i]
    found = search_chunks(db, USER_ID, vectors[i], k=K)
    hit = False
    for chunk in found:
        if names.get(chunk["document_id"]) == q["file"] and chunk["page"] == q["page"]:
            hit = True
    if hit:
        hits += 1
    else:
        print("MISS:", q["question"])

db.close()

# Print the result and save it for later steps
rate = hits / len(questions)
print(f"Hit rate: {hits}/{len(questions)} = {rate:.0%}")
# Update results.json without erasing other metrics
try:
    results = json.load(open("evals/results.json"))
except FileNotFoundError:
    results = {}
results["hit_rate"] = rate
results["k"] = K
json.dump(results, open("evals/results.json", "w"), indent=2)
