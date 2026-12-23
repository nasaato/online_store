"""Пароли, токены и проверка того, кто делает запрос."""
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, TOKEN_HOURS
from app.database import get_db
from app.models import User

password_hasher = PasswordHash.recommended()  # Argon2
bearer = HTTPBearer(auto_error=False)  # ошибку 401 отдаём сами


def create_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET_KEY, algorithm="HS256")


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """Пользователь берётся только из токена, а не из тела запроса."""
    if credentials is None:
        raise HTTPException(401, "Нужно войти")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:  # подделан или просрочен
        raise HTTPException(401, "Недействительный токен")
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise HTTPException(401, "Пользователь не найден")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":  # роль читаем из базы
        raise HTTPException(403, "Только для администратора")
    return user
