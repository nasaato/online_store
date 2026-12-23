"""Заполняет базу тестовыми товарами. Запуск: python seed.py"""
from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Category, Product

DATA = {
    "Электроника": [("Наушники", 2500, 15), ("Клавиатура", 3200, 10),
                    ("Мышь", 1200, 25), ("Веб-камера", 4100, 5)],
    "Книги": [("Чистый код", 1500, 8), ("Изучаем Python", 2100, 12),
              ("Алгоритмы", 1800, 7), ("Рефакторинг", 1900, 1)],
    "Дом": [("Кружка", 400, 40), ("Настольная лампа", 1700, 9),
            ("Плед", 2200, 6), ("Термос", 1300, 0)],
}

Base.metadata.create_all(engine)

with SessionLocal.begin() as db:  # всё сохранится разом в конце блока
    if db.scalar(select(Product).limit(1)):
        print("Товары уже есть, пропускаю")
    else:
        for category_name, products in DATA.items():
            category = Category(name=category_name)
            db.add(category)
            db.flush()  # чтобы получить category.id
            for name, price, stock in products:
                db.add(Product(name=name, description=f"Описание товара «{name}»",
                               price=price, stock=stock, category_id=category.id))
        print("Готово")
