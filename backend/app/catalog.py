"""Каталог: категории, список товаров, один товар. Доступен без входа."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Product
from app.schemas import CategoryOut, ProductOut

router = APIRouter()


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.name)).all()


@router.get("/products", response_model=list[ProductOut])
def list_products(
    search: str = "",
    category_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = select(Product).where(Product.is_active)  # удалённые не показываем
    if search.strip():
        # без учёта регистра; autoescape: % и _ ищутся как обычные символы
        query = query.where(Product.name.icontains(search.strip(), autoescape=True))
    if category_id is not None:
        query = query.where(Product.category_id == category_id)
    return db.scalars(query.order_by(Product.id)).all()


@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None or not product.is_active:
        raise HTTPException(404, "Товар не найден")
    return product
