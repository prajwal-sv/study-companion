from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.auth.passwords import check_password, hash_password
from backend.core.auth.tokens import create_token
from backend.core.db.database import get_db
from backend.core.db.models import User

router = APIRouter(prefix="/api/auth")

class Credentials(BaseModel):
    email : str 
    password : str

@router.post("/register")
def register(data:Credentials , db:Session = Depends(get_db)):
    existing  = db.query(User).filter(User.email == data.email ).first()
    if existing :
        raise HTTPException(status_code=400, detail="Email already registered")

    user =  User(email = data.email , password_hash = hash_password(data.password))


    db.add(user)
    db.commit()
    return {"id":user.id ,"email":user.email}

@router.post("/login")
def login(data : Credentials , db:Session = Depends(get_db)):
    user =  db.query(User).filter(User.email == data.email).first()

    if user is None or not check_password(data.password , user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    return {"access_token": create_token(user.id)}


