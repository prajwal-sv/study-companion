import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.core.llm_gateway.gateway import generate_stream
from backend.core.rate_limit import rate_limit
from backend.features.chat.service import (
    NOT_FOUND,
    answer_question,
    build_prompt,
    find_chunks,
    make_citations,
)

router = APIRouter()


# The request body: just the question text
class Question(BaseModel):
    question: str


# POST /api/chat/ask: answer a question from the logged-in user's notes
# At most 10 questions per minute per user
# 10 per minute, and 50 AI requests per day in total
@router.post("/ask", dependencies=[Depends(rate_limit("chat", 10)),
                                   Depends(rate_limit("ai-day", 50, 86400))])
def ask(data: Question, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return answer_question(db, user.id, data.question)


# Turn a Python dict into one SSE message
def sse(data):
    return "data: " + json.dumps(data) + "\n\n"


# POST /api/chat/stream: same as /ask, but the answer arrives piece by piece
# Same limit for the streaming version
@router.post("/stream", dependencies=[Depends(rate_limit("chat", 10)),
                                      Depends(rate_limit("ai-day", 50, 86400))])
def stream(data: Question, user=Depends(get_current_user), db: Session = Depends(get_db)):
    # Search the database first, so the stream itself does not need the database
    chunks = find_chunks(db, user.id, data.question)

    def events():
        if not chunks:
            yield sse({"token": NOT_FOUND})
            yield sse({"citations": []})
            return
        for token in generate_stream(build_prompt(data.question, chunks), feature="chat"):
            yield sse({"token": token})
        yield sse({"citations": make_citations(chunks)})

    return StreamingResponse(events(), media_type="text/event-stream")

