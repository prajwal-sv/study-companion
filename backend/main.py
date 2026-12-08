from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from backend.core.auth.routes import router as auth_router
from backend.core.registry import discover

app = FastAPI(title="AI Study Companion")

# Allow the frontend (port 3000) to call this API from the browser
# Allow the frontend to call this API; the address comes from FRONTEND_URL
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

# Load every enabled feature found in backend/features
features = [f for f in discover() if f.enabled]

for feature in features:
    app.include_router(feature.router, prefix=f"/api/{feature.name}")


# The frontend sidebar is built from this list
@app.get("/api/features")
def list_features():
    return [{"name": f.name, "title": f.title, "icon": f.icon} for f in features]


@app.get("/")
def health():
    return {"status": "ok"}