from fastapi import FastAPI

from backend.core.auth.routes import router as auth_router

app =  FastAPI(title="AI Study Companion")

app.include_router(auth_router)
@app.get("/")
def health():
    return {"status" : "ok "}