from app.database import SessionLocal
from app.models import User


def add_to_cart(client, headers, quantity):
    return client.post("/cart/items", json={"product_id": 1, "quantity": quantity}, headers=headers)


def test_register_and_login(client, make_user):
    make_user()
    response = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    assert response.status_code == 200
    assert response.json()["token"]


def test_product_list(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Мышь"


def test_add_to_cart(client, make_user):
    response = add_to_cart(client, make_user(), 2)
    assert response.status_code == 201
    assert response.json()["items"][0]["quantity"] == 2


def test_order_reduces_stock_and_clears_cart(client, make_user):
    headers = make_user()
    add_to_cart(client, headers, 2)
    response = client.post("/orders", headers=headers)
    assert response.status_code == 201
    assert float(response.json()["total"]) == 2400
    assert client.get("/products/1").json()["stock"] == 3
    assert client.get("/cart", headers=headers).json()["items"] == []


def test_order_over_stock_returns_409(client, make_user):
    first = make_user("first@example.com")
    second = make_user("second@example.com")
    add_to_cart(client, first, 4)
    add_to_cart(client, second, 4)  # пока на складе 5, в корзину можно
    assert client.post("/orders", headers=first).status_code == 201

    response = client.post("/orders", headers=second)  # осталась 1 штука
    assert response.status_code == 409
    assert "error" in response.json()
    # ничего не изменилось
    assert client.get("/products/1").json()["stock"] == 1
    assert client.get("/cart", headers=second).json()["items"][0]["quantity"] == 4
    assert client.get("/orders", headers=second).json() == []


def test_foreign_order_returns_404(client, make_user):
    owner = make_user("owner@example.com")
    add_to_cart(client, owner, 1)
    order_id = client.post("/orders", headers=owner).json()["id"]

    stranger = make_user("stranger@example.com")
    assert client.get(f"/orders/{order_id}", headers=stranger).status_code == 404
    assert client.get(f"/orders/{order_id}", headers=owner).status_code == 200


def test_regular_user_cannot_create_product(client, make_user):
    product = {"name": "Коврик", "price": 500, "stock": 1, "category_id": 1}
    response = client.post("/products", json=product, headers=make_user())
    assert response.status_code == 403


def test_admin_can_restore_product(client, make_user):
    headers = make_user("admin@example.com")
    with SessionLocal.begin() as db:
        db.query(User).filter_by(email="admin@example.com").update({"role": "admin"})

    assert client.delete("/products/1", headers=headers).status_code == 204
    assert client.get("/products/1").status_code == 404
    response = client.post("/admin/deleted-products/1/restore", headers=headers)
    assert response.status_code == 200
    assert client.get("/products/1").status_code == 200