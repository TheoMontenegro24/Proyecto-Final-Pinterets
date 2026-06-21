from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from backend.config.db_config import get_session, User
from backend.services.auth_service import AuthService
from pydantic import BaseModel

router = APIRouter(prefix="/api/auth", tags=["Auth"])

class AuthSchema(BaseModel):
    username: str
    password: str

@router.post("/register")
def register(data: AuthSchema, db: Session = Depends(get_session)):
    existing_user = db.exec(select(User).where(User.username == data.username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="El nombre de usuario ya está registrado.")
    
    hashed_password = AuthService.hash_password(data.password)
    new_user = User(username=data.username, password_hash=hashed_password)
    
    db.add(new_user)
    db.commit()
    return {"status": "success", "message": "Usuario creado exitosamente"}

@router.post("/login")
def login(data: AuthSchema, db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.username == data.username)).first()
    if not user or not AuthService.verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas.")
    
    token = AuthService.create_token(user.username, user.id)
    return {
        "status": "success", 
        "token": token, 
        "username": user.username,
        "user_id": user.id
    }