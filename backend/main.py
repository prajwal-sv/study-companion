from fastapi import FastAPI

from backend.core.auth.routes import router as auth_router
from backend.core.registry import discover

app =  FastAPI(title="AI Study Companion")

app.include_router(auth_router)

features = [f for f in discover() if f.enabled]

for feature in features:
    app.include_router(feature.router, prefix=f"/api/{feature.name}")
    
@app.get("/api/features")
def list_features():
    return [{"name": f.name, "title": f.title, "icon": f.icon} for f in features]


@app.get("/")
def health():
    return {"status" : "ok "}