# The business logic lives here; routes call these functions
from pypdf import PdfReader

from backend.core.db.database import SessionLocal
from backend.core.db.models import Chunk, Document
from backend.core.llm_gateway.embeddings import embed_texts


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



# Background job: read, chunk and embed one document, updating its status
def ingest_document(doc_id):
    # A background job needs its own database session
    db = SessionLocal()
    doc = db.query(Document).filter(Document.id == doc_id).first()
    try:
        doc.status = "parsing"
        db.commit()

        pages = read_pdf(doc.storage_url)
        chunks = chunk_pages(pages)
        if not chunks:
            raise ValueError("No text found in this PDF")

        # Embed all chunk texts, then save one row per chunk (owned by the user)
        vectors = embed_texts([c["text"] for c in chunks])
        for c, vector in zip(chunks, vectors):
            db.add(Chunk(document_id=doc.id, user_id=doc.user_id,
                         text=c["text"], page=c["page"], embedding=vector))

        doc.status = "ready"
        db.commit()
    except Exception as error:
        # Undo half-saved chunks, then mark the document as failed
        db.rollback()
        print("Ingestion failed:", error)
        doc.status = "failed"
        db.commit()
    finally:
        db.close()