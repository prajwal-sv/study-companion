# One tiny endpoint, so we can prove the feature is auto-loaded.
from fastapi import APIRouter , Depends
from backend.core.auth.current_user import get_current_user
router = APIRouter()


# GET /api/library/documents returns an empty list for now.
@router.get("/documents")
def list_documents(user = Depends(get_current_user)):
    return []

