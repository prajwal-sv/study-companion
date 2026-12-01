from backend.core.db.models import Chunk


# Find the k chunks closest to the question vector, only from this user's chunks
def search_chunks(db, user_id, question_vector, k=4):
    # Cosine distance: 0 means identical meaning, bigger means less similar
    distance = Chunk.embedding.cosine_distance(question_vector)
    rows = (
        db.query(Chunk, distance)
        .filter(Chunk.user_id == user_id)
        .order_by(distance)
        .limit(k)
        .all()
    )
    return [
        {"text": c.text, "page": c.page, "document_id": c.document_id, "distance": d}
        for c, d in rows
    ]