from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.account.service import export_data
from backend.features.account.service import delete_account, export_data
router = APIRouter()


# GET /api/account/export: all data of the logged-in user as JSON
@router.get("/export")
def export(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return export_data(db, user)



# DELETE /api/account/me?confirm=DELETE: permanently delete the user and all their data
@router.delete("/me")
def delete_me(confirm: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if confirm != "DELETE":
        raise HTTPException(status_code=400, detail="Add ?confirm=DELETE to delete everything")
    delete_account(db, user.id)
    return {"deleted": True}