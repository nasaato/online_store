"""Какие данные принимает и отдаёт API."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class Credentials(BaseModel):
    email: str = Field(max_length=255, pattern=r"^\s*[^@\s]+@[^@\s]+\.[^@\s]+\s*$")
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    """Хэша пароля здесь нет, поэтому он не попадёт в ответ."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str


class TokenOut(BaseModel):
    token: str
    user: UserOut


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: Decimal  # в JSON приходит строкой, например "2500.00"
    stock: int
    category_id: int


class CartAdd(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=1000)


class CartUpdate(BaseModel):
    quantity: int = Field(ge=1, le=1000)


class CartLine(BaseModel):
    id: int
    product_id: int
    name: str
    price: Decimal
    quantity: int
    stock: int
    available: bool  # False, если товар удалён из каталога
    line_total: Decimal


class CartOut(BaseModel):
    items: list[CartLine]
    total: Decimal


class OrderLine(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    price: Decimal
    quantity: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    total: Decimal
    created_at: datetime
    items: list[OrderLine]


class ProductIn(BaseModel):
    """Данные товара от администратора."""
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0, le=1_000_000)
    category_id: int
