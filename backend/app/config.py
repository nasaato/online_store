"""Настройки берутся из переменных окружения, чтобы секреты не попали в код."""
import os

from dotenv import load_dotenv

load_dotenv()  # читает файл .env при локальном запуске

# Neon выдаёт строку postgresql://, а SQLAlchemy нужно указать драйвер psycopg
DATABASE_URL = os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://", 1
)
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5500")
