# Онлайн-магазин «Лавка»

Покупатель регистрируется, ищет товары, собирает корзину и оформляет заказ. Администратор управляет товарами.

- Сайт: https://nasaato.github.io/online_store/
- API: https://online-store-tmyf.onrender.com (документация: `/docs`)
- Видео: https://youtu.be/k2_EGITW0wE

Бесплатный сервер Render засыпает без запросов, поэтому первое открытие может занять около минуты.

## Тестовый администратор

- Email: `admin@example.com`
- Пароль: `admin_password`

## Стек

FastAPI, SQLAlchemy, PostgreSQL (Neon), JWT, Argon2, HTML/CSS/JavaScript без фреймворков, pytest.

## Локальный запуск

Нужны Python 3.11+, Git и база PostgreSQL (подойдёт бесплатный проект на neon.com).

```bash
git clone https://github.com/nasaato/online_store.git
cd online_store/backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
```

### Переменные окружения (`backend/.env`)

| Переменная | Значение |
|---|---|
| `DATABASE_URL` | строка подключения к PostgreSQL |
| `SECRET_KEY` | ключ для подписи токенов: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `FRONTEND_ORIGIN` | `http://localhost:5500` |

### Заполнение базы и запуск

```bash
python seed.py                  # 12 товаров в 3 категориях
uvicorn app.main:app --reload
```

Во втором терминале, из корня проекта:

```bash
cd frontend
python -m http.server 5500
```

Откройте http://localhost:5500.

Чтобы назначить администратора, зарегистрируйтесь на сайте и выполните в `backend`:

```bash
python make_admin.py email@example.com
```

## Тесты

```bash
cd backend
pytest -v
```


## Схема базы данных

![Схема базы данных](docs/db-schema.png)


Тесты используют временную базу SQLite и не трогают данные в PostgreSQL.

## API

| Метод и путь | Что делает | Доступ |
|---|---|---|
| `POST /auth/register`, `POST /auth/login` | регистрация и вход | все |
| `GET /auth/me` | текущий пользователь | вошедший |
| `GET /categories`, `GET /products`, `GET /products/{id}` | каталог, поиск (`search`), фильтр (`category_id`) | все |
| `GET /cart`, `POST /cart/items`, `PATCH`/`DELETE /cart/items/{id}` | корзина | вошедший |
| `POST /orders`, `GET /orders`, `GET /orders/{id}` | заказы | вошедший |
| `POST /products`, `PUT`/`DELETE /products/{id}` | управление товарами | admin |
| `GET /admin/deleted-products`, `POST /admin/deleted-products/{id}/restore` | список удалённых товаров и восстановление | admin |

Ошибки возвращаются в формате `{"error": "..."}`.

## Деплой

- Frontend: GitHub Actions публикует папку `frontend` на GitHub Pages при пуше в `main`.
- Backend: Render (Root Directory `backend`), переменные окружения заданы в панели Render.
- База: Neon. CORS разрешён только для `https://nasaato.github.io`.
