import os

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.core.db.models import Document , Chunk
from backend.features.library.service import ingest_document

router = APIRouter()

# Folder where uploaded files are saved
UPLOAD_FOLDER = "uploads"


# GET /api/library/documents: only for logged-in users, empty list for now
@router.get("/documents")
def list_documents(user=Depends(get_current_user),db : Session = Depends(get_db)):
    docs =(
        db.query(Document)
        .filter(Document.user_id == user.id)
        .order_by(Document.id.desc())
        .all()

    )
    return [{"id": d.id, "filename": d.filename, "status": d.status} for d in docs]


# POST /api/library/upload: save a PDF, add a "queued" row, start ingestion in the background
@router.post("/upload")
def upload(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Only PDFs are allowed for now
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Create the row first, so we get an id to use as the saved file name
    doc = Document(user_id=user.id, filename=file.filename, type="pdf", status="queued")
    db.add(doc)
    db.commit()

    # Save the file as uploads/<id>.pdf (the user's file name is never used as a path)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    path = f"{UPLOAD_FOLDER}/{doc.id}.pdf"
    with open(path, "wb") as f:
        f.write(file.file.read())

    # Remember where the file is stored
    doc.storage_url = path
    db.commit()

    # Start reading, chunking and embedding after the response is sent
    background_tasks.add_task(ingest_document, doc.id)

    return {"id": doc.id, "filename": doc.filename, "status": doc.status}




# GET /api/library/page: the text of one page of one of the user's documents (for the source viewer)
@router.get("/page")
def get_page(
    document_id: int,
    page: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Both the document and its chunks must belong to the logged-in user
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")

    chunks = (
        db.query(Chunk)
        .filter(Chunk.document_id == document_id, Chunk.user_id == user.id, Chunk.page == page)
        .order_by(Chunk.id)
        .all()
    )
    if not chunks:
        raise HTTPException(status_code=404, detail="Page not found")

    return {"filename": doc.filename, "page": page, "text": "\n\n".join(c.text for c in chunks)}