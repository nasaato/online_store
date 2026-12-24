"""Общая подготовка тестов. Тесты работают на временной SQLite, а не в Neon."""
import os
import tempfile

# Важно: задать до импорта app, иначе тесты подключатся к настоящей базе
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["SECRET_KEY"] = "test-secret-key-only-for-tests-1234567890"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Category, Product


@pytest.fixture
def client():
    """Перед каждым тестом чистая база с одним товаром (остаток 5)."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as db:
        db.add(Category(id=1, name="Электроника"))
        db.add(Product(id=1, name="Мышь", price=1200, stock=5, category_id=1))
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def make_user(client):
    """Регистрирует пользователя и возвращает заголовок с его токеном."""
    def _make_user(email="user@example.com"):
        response = client.post("/auth/register", json={"email": email, "password": "password123"})
        assert response.status_code == 201
        return {"Authorization": f"Bearer {response.json()['token']}"}
    return _make_user
