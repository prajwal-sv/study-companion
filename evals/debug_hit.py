import json

from backend.core.db.database import SessionLocal
from backend.core.db.models import Document
from backend.core.llm_gateway.embeddings import embed_texts
from backend.core.retrieval.search import search_chunks

USER_ID = 9

# Take only the first question
q = json.load(open("evals/dataset.json", encoding="utf-8"))[0]
vector = embed_texts([q["question"]])[0]

db = SessionLocal()

# Show every document in the database (all users), so we can compare names
print("DOCUMENTS IN DB:")
for doc in db.query(Document).all():
    print("  id", doc.id, "| user", doc.user_id, "|", doc.filename, "|", doc.status)

# Show what the dataset expects
print("EXPECTED:", q["file"], "page", q["page"])

# Show what retrieval returns for this user
print("RETRIEVED for user", USER_ID, ":")
for chunk in search_chunks(db, USER_ID, vector, k=4):
    print("  document", chunk["document_id"], "page", chunk["page"], "distance", round(chunk["distance"], 3))

db.close()