"""Назначает администратора. Запуск: python make_admin.py email@example.com"""
import sys

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User

if len(sys.argv) != 2:
    sys.exit("Использование: python make_admin.py nasaatoischenbekov@gmail.com")

with SessionLocal.begin() as db:
    user = db.scalar(select(User).where(User.email == sys.argv[1].strip().lower()))
    if user is None:
        sys.exit("Нет такого пользователя: сначала зарегистрируйтесь")
    user.role = "admin"
    print("Готово")
