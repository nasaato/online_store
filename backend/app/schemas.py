"""Какие данные принимает и отдаёт API."""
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
