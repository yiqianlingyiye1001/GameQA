"""注册/登录 Controller（薄层）。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.app.backend.database import get_db
from src.app.backend.schemas.user import (
    RegisterRequest, LoginRequest, UserResponse,
)
from src.app.backend.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    ok, msg, user = auth_service.register(
        db, req.username, req.password, req.nickname, req.invite_code)
    if not ok:
        raise HTTPException(400, msg)
    return user

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    ok, msg, token = auth_service.login(db, req.username, req.password)
    if not ok:
        raise HTTPException(401, msg)
    return {"ok": True, "token": token}