"""Корзина. Всегда только своя: user берётся из токена."""
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Product, User
from app.schemas import CartAdd, CartOut, CartUpdate
from app.security import get_current_user

router = APIRouter(prefix="/cart")


def build_cart(db: Session, user: User) -> dict:
    """Собирает корзину. Цены берутся из базы в момент запроса."""
    rows = db.execute(
        select(CartItem, Product)
        .join(Product, Product.id == CartItem.product_id)
        .where(CartItem.user_id == user.id)
        .order_by(CartItem.id)
    ).all()
    items = [
        {
            "id": item.id,
            "product_id": product.id,
            "name": product.name,
            "price": product.price,
            "quantity": item.quantity,
            "stock": product.stock,
            "available": product.is_active,
            "line_total": product.price * item.quantity,
        }
        for item, product in rows
    ]
    total = sum((i["line_total"] for i in items if i["available"]), Decimal("0"))
    return {"items": items, "total": total}


def find_own_item(db: Session, user: User, item_id: int) -> CartItem:
    item = db.get(CartItem, item_id)
    if item is None or item.user_id != user.id:
        # чужая строка выглядит так же, как несуществующая
        raise HTTPException(404, "Позиция не найдена")
    return item


def check_product(product: Product | None, quantity: int):
    if product is None or not product.is_active:
        raise HTTPException(404, "Товар не найден")
    if quantity > product.stock:
        raise HTTPException(409, f"На складе только {product.stock} шт.")


@router.get("", response_model=CartOut)
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return build_cart(db, user)


@router.post("/items", response_model=CartOut, status_code=201)
def add_item(
    data: CartAdd,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(CartItem).where(
            CartItem.user_id == user.id, CartItem.product_id == data.product_id
        )
    )
    # если товар уже в корзине, количество складывается
    quantity = data.quantity + (item.quantity if item else 0)
    check_product(db.get(Product, data.product_id), quantity)
    if item:
        item.quantity = quantity
    else:
        db.add(CartItem(user_id=user.id, product_id=data.product_id, quantity=quantity))
    try:
        db.commit()
    except IntegrityError:  # два одновременных добавления одного товара
        raise HTTPException(409, "Корзина изменилась, повторите")
    return build_cart(db, user)


@router.patch("/items/{item_id}", response_model=CartOut)
def update_item(
    item_id: int,
    data: CartUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = find_own_item(db, user, item_id)
    check_product(db.get(Product, item.product_id), data.quantity)
    item.quantity = data.quantity
    db.commit()
    return build_cart(db, user)


@router.delete("/items/{item_id}", response_model=CartOut)
def delete_item(
    item_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.delete(find_own_item(db, user, item_id))
    db.commit()
    return build_cart(db, user)
