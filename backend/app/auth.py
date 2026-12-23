"""Регистрация и вход."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import Credentials, TokenOut, UserOut
from app.security import create_token, get_current_user, password_hasher

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=TokenOut, status_code=201)
def register(data: Credentials, db: Session = Depends(get_db)):
    user = User(
        email=data.email.strip().lower(),
        password_hash=password_hasher.hash(data.password),
        role="user",  # админом при регистрации стать нельзя
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # email уникален на уровне базы
        raise HTTPException(409, "Такой email уже зарегистрирован")
    return {"token": create_token(user.id), "user": user}


@router.post("/login", response_model=TokenOut)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if user is None or not password_hasher.verify(data.password, user.password_hash):
        # одинаковый ответ: не подсказываем, есть ли такой email
        raise HTTPException(401, "Неверный email или пароль")
    return {"token": create_token(user.id), "user": user}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
