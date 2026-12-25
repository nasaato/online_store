"""Управление товарами. Только для роли admin."""
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Product
from app.schemas import ProductIn, ProductOut
from app.security import require_admin

# require_admin применяется ко всем адресам этого роутера
router = APIRouter(prefix="/products", dependencies=[Depends(require_admin)])


def check_category(db: Session, category_id: int):
    if db.get(Category, category_id) is None:
        raise HTTPException(400, "Такой категории нет")


def find_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None or not product.is_active:
        raise HTTPException(404, "Товар не найден")
    return product


@router.post("", response_model=ProductOut, status_code=201)
def create_product(data: ProductIn, db: Session = Depends(get_db)):
    check_category(db, data.category_id)
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    return product


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductIn, db: Session = Depends(get_db)):
    product = find_product(db, product_id)
    check_category(db, data.category_id)
    for field, value in data.model_dump().items():
        setattr(product, field, value)
    db.commit()
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    find_product(db, product_id).is_active = False  # мягкое удаление
    db.commit()
    return Response(status_code=204)

trash_router = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])


@trash_router.get("/deleted-products", response_model=list[ProductOut])
def list_deleted(db: Session = Depends(get_db)):
    return db.scalars(
        select(Product).where(Product.is_active.is_(False)).order_by(Product.id)
    ).all()


@trash_router.post("/deleted-products/{product_id}/restore", response_model=ProductOut)
def restore_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None or product.is_active:
        raise HTTPException(404, "Удалённый товар не найден")
    product.is_active = True
    db.commit()
    return product