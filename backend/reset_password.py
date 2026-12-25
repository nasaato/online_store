"""Меняет пароль пользователя. Запуск: python reset_password.py email@example.com"""
import sys
from getpass import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from app.security import password_hasher

if len(sys.argv) != 2:
    sys.exit("Использование: python reset_password.py email@example.com")

password = getpass("Новый пароль (не отображается): ")
if len(password) < 8:
    sys.exit("Пароль должен быть не короче 8 символов")

with SessionLocal.begin() as db:
    user = db.scalar(select(User).where(User.email == sys.argv[1].strip().lower()))
    if user is None:
        sys.exit("Пользователь не найден")
    user.password_hash = password_hasher.hash(password)
    print(f"Пароль изменён, роль: {user.role}")