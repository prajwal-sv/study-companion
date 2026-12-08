from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.account.service import export_data

router = APIRouter()


# GET /api/account/export: all data of the logged-in user as JSON
@router.get("/export")
def export(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return export_data(db, user)