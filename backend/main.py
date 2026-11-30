from fastapi import FastAPI

app =  FastAPI(title="AI Study Companion")


@app.get("/")
def health():
    return {"status" : "ok "}