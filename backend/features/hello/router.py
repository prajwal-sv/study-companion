from fastapi import APIRouter

from .service import get_message

# The API endpoints of this feature (the app adds the /api/<name> prefix)
router = APIRouter()


# GET /api/<name>/ returns a message from the service
@router.get("/")
def read_root():
    return {"message": get_message()}