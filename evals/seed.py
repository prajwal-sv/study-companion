import sys

from backend.core.db.database import SessionLocal
from backend.core.db.models import Document, User
from backend.features.library.service import ingest_document
from evals.load_questions import load_questions

EMAIL = "eval@example.com"

db = SessionLocal()

# Stop if the eval user already exists (so we never load the PDFs twice)
existing = db.query(User).filter(User.email == EMAIL).first()
if existing:
    print("Eval user already exists, id", existing.id)
    sys.exit()

# Create the eval user (it is never used to log in)
user = User(email=EMAIL, password_hash="not-a-real-login")
db.add(user)
db.commit()

# Load each PDF that the questions use: save a row, then ingest it
for name in sorted({q["file"] for q in load_questions()}):
    doc = Document(user_id=user.id, filename=name, type="pdf",
                   status="queued", storage_url="evals/docs/" + name)
    db.add(doc)
    db.commit()
    ingest_document(doc.id)
    db.refresh(doc)
    print(name, "->", doc.status)
    # Fail loudly, so CI turns red if a PDF could not be loaded
    if doc.status != "ready":
        sys.exit(1)

print("EVAL USER ID:", user.id)
db.close()