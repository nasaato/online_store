"""Оформление заказа и история заказов."""
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Order, OrderItem, Product, User
from app.schemas import OrderOut
from app.security import get_current_user

router = APIRouter(prefix="/orders")


@router.post("", response_model=OrderOut, status_code=201)
def create_order(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Всё до db.commit() — одна транзакция.

    Если возникнет любая ошибка, commit не выполнится, сессия закроется
    и база откатит все изменения.
    """
    # 1. Блокируем корзину: двойной клик не создаст два заказа
    cart = db.scalars(
        select(CartItem)
        .where(CartItem.user_id == user.id)
        .order_by(CartItem.id)
        .with_for_update()
    ).all()
    if not cart:
        raise HTTPException(400, "Корзина пуста")

    # 2. Блокируем товары: другой покупатель подождёт, пока мы закончим.
    # Порядок по id нужен, чтобы два заказа не заблокировали друг друга
    products = db.scalars(
        select(Product)
        .where(Product.id.in_([item.product_id for item in cart]))
        .order_by(Product.id)
        .with_for_update()
    ).all()
    by_id = {product.id: product for product in products}

    order = Order(user_id=user.id, total=Decimal("0"))
    for item in cart:
        product = by_id[item.product_id]
        # 3. Проверяем склад
        if not product.is_active:
            raise HTTPException(409, f"Товар «{product.name}» больше не продаётся")
        if product.stock < item.quantity:
            raise HTTPException(
                409, f"«{product.name}»: на складе только {product.stock} шт."
            )
        # 4. Списываем остаток, цену берём из базы
        product.stock -= item.quantity
        order.total += product.price * item.quantity
        order.items.append(
            OrderItem(
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=item.quantity,
            )
        )
        # 5. Убираем из корзины
        db.delete(item)

    db.add(order)
    db.commit()  # только здесь всё сохраняется разом
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(
        select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())
    ).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if order is None or order.user_id != user.id:
        raise HTTPException(404, "Заказ не найден")  # чужой = несуществующий
    return order
