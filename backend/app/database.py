"""Подключение к базе."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL

# pool_pre_ping: проверить соединение перед использованием (Neon засыпает)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Одна сессия на один запрос, после ответа закрывается."""
    with SessionLocal() as db:
        yield db
