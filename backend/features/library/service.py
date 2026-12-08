# The business logic lives here; routes call these functions
import os

from fastapi import HTTPException
from pypdf import PdfReader
from redis.exceptions import RedisError

from backend.core.db.database import SessionLocal
from backend.core.db.models import Chunk, Document
from backend.core.llm_gateway.embeddings import embed_texts
from backend.core.redis_client import get_redis


# Read a PDF and return a list like [{"page": 1, "text": "..."}, ...]
def read_pdf(path):
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        # Skip pages with no text (for example scanned images)
        if text:
            pages.append({"page": number, "text": text})
    return pages



# Cut each page into overlapping pieces of about 300 words
def chunk_pages(pages, size=300, overlap=50):
    chunks = []
    for p in pages:
        words = p["text"].split()
        start = 0
        while start < len(words):
            piece = words[start:start + size]
            chunks.append({"page": p["page"], "text": " ".join(piece)})
            # Stop once this piece reached the end of the page
            if start + size >= len(words):
                break
            start += size - overlap
    return chunks


def delete_document(db, user_id, document_id):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == user_id)
        .with_for_update()
        .first()
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")

    # Cached answers may cite this document, so remove them before deleting its chunks.
    redis = get_redis()
    try:
        for key in redis.scan_iter(f"answer:{user_id}:*"):
            redis.delete(key)
    except RedisError as error:
        raise HTTPException(
            status_code=503,
            detail="Cached answers could not be cleared; the document was not deleted",
        ) from error

    storage_path = doc.storage_url
    db.query(Chunk).filter(
        Chunk.document_id == document_id,
        Chunk.user_id == user_id,
    ).delete(synchronize_session=False)
    db.delete(doc)
    db.commit()

    if storage_path and os.path.exists(storage_path):
        try:
            os.remove(storage_path)
        except OSError as error:
            raise HTTPException(
                status_code=500,
                detail="The document was removed, but its uploaded PDF could not be deleted",
            ) from error

    return {"deleted": True, "id": document_id}



# Background job: read, chunk and embed one document, updating its status
def ingest_document(doc_id):
    # A background job needs its own database session
    db = SessionLocal()
    try:
        doc = (
            db.query(Document)
            .filter(Document.id == doc_id)
            .with_for_update()
            .first()
        )
        if doc is None:
            return

        doc.status = "parsing"
        storage_path = doc.storage_url
        db.commit()

        pages = read_pdf(storage_path)
        chunks = chunk_pages(pages)
        if not chunks:
            raise ValueError("No text found in this PDF")

        # Embed all chunk texts, then save one row per chunk (owned by the user)
        vectors = embed_texts([c["text"] for c in chunks])
        doc = (
            db.query(Document)
            .filter(Document.id == doc_id)
            .with_for_update()
            .first()
        )
        if doc is None:
            return

        for c, vector in zip(chunks, vectors):
            db.add(Chunk(document_id=doc.id, user_id=doc.user_id,
                         text=c["text"], page=c["page"], embedding=vector))

        doc.status = "ready"
        db.commit()
    except Exception as error:
        # Undo half-saved chunks, then mark the document as failed
        db.rollback()
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if doc is not None:
            print("Ingestion failed:", error)
            doc.status = "failed"
            db.commit()
    finally:
        db.close()