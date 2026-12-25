"""Точка входа: создаёт приложение."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import admin, auth, cart, catalog, models, orders  # noqa: F401  (models: чтобы SQLAlchemy узнала о таблицах)
from app.config import FRONTEND_ORIGIN
from app.database import Base, engine
from app.errors import setup_errors


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # создаёт недостающие таблицы при старте
    yield


app = FastAPI(title="Shop API", lifespan=lifespan)

# Запросы из браузера разрешены только с нашего фронтенда, без "*"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
setup_errors(app)
app.include_router(auth.router)
app.include_router(catalog.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(admin.router)
app.include_router(admin.trash_router)


@app.get("/health")
def health():
    return {"status": "ok"}
