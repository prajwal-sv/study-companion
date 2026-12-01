import uuid

from backend.core.db.database import SessionLocal
from backend.core.db.models import Chunk, Document, User
from backend.core.retrieval.search import search_chunks


# Make a user who owns one ready document with one chunk
def make_user_with_chunk(db, text, vector):
    user = User(email=f"{uuid.uuid4()}@test.com", password_hash="x")
    db.add(user)
    db.commit()
    doc = Document(user_id=user.id, filename="t.pdf", type="pdf", status="ready")
    db.add(doc)
    db.commit()
    db.add(Chunk(document_id=doc.id, user_id=user.id, text=text, page=1, embedding=vector))
    db.commit()
    return user


# Two users have chunks with the SAME vector; each must only find their own
def test_search_never_returns_another_users_chunks():
    db = SessionLocal()
    same_vector = [1.0] + [0.0] * 3071
    alice = make_user_with_chunk(db, "alice secret", same_vector)
    bob = make_user_with_chunk(db, "bob secret", same_vector)
    ids = [alice.id, bob.id]
    try:
        alice_results = search_chunks(db, alice.id, same_vector)
        bob_results = search_chunks(db, bob.id, same_vector)

        assert [r["text"] for r in alice_results] == ["alice secret"]
        assert [r["text"] for r in bob_results] == ["bob secret"]
    finally:
        # Remove the test rows so the real database stays clean
        db.query(Chunk).filter(Chunk.user_id.in_(ids)).delete()
        db.query(Document).filter(Document.user_id.in_(ids)).delete()
        db.query(User).filter(User.id.in_(ids)).delete()
        db.commit()
        db.close()