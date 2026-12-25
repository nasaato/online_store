// Локально ходим на свой бэкенд, на GitHub Pages — на Render
const API = ["localhost", "127.0.0.1"].includes(location.hostname)
  ? "http://localhost:8000"
  : "https://online-store-tmyf.onrender.com";

const app = document.getElementById("app");
const message = document.getElementById("message");
const filter = { search: "", category: "" };
let user = null;

// Создаёт элемент. Текст вставляется только как текст, а не HTML (защита от XSS)
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter((c) => c !== null));
  return node;
}

const money = (value) => Number(value).toLocaleString("ru-RU") + " сом";
const date = (value) => new Date(value + "Z").toLocaleString("ru-RU", {
  day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit",
});
const price = (value) => el("span", { className: "price" }, money(value));
const link = (href, text) => el("a", { href }, text);
const go = (hash) => (location.hash === hash ? render() : (location.hash = hash));

async function api(path, method = "GET", body) {
  const headers = {};
  const token = localStorage.getItem("token");
  if (token) headers.Authorization = "Bearer " + token;
  if (body) headers["Content-Type"] = "application/json";
  const response = await fetch(API + path, { method, headers, body: body && JSON.stringify(body) });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    if (response.status === 401 && token) logout();
    throw new Error(data.error);
  }
  return data;
}

// Кнопка с действием: блокируется на время запроса, ошибка выводится наверху
function button(text, action, disabled = false) {
  const node = el("button", { type: "button", disabled }, text);
  node.onclick = async () => {
    node.disabled = true;
    message.textContent = "";
    try { await action(); } catch (error) { message.textContent = error.message; }
    node.disabled = disabled;
  };
  return node;
}

function form(submitText, fields, onSubmit) {
  const node = el("form", { className: "stack" }, ...fields, el("button", {}, submitText));
  node.onsubmit = async (event) => {
    event.preventDefault();
    message.textContent = "";
    try { await onSubmit(); } catch (error) { message.textContent = error.message; }
  };
  return node;
}

function logout() {
  localStorage.removeItem("token");
  user = null;
  drawNav();
  go("#/login");
}

function drawNav() {
  const nav = document.getElementById("nav");
  nav.replaceChildren(link("#/", "Каталог"));
  if (!user) return nav.append(link("#/login", "Войти"));
  nav.append(link("#/cart", "Корзина"), link("#/orders", "Мои заказы"));
  if (user.role === "admin") nav.append(link("#/admin", "Админка"));
  nav.append(el("span", {}, user.email), button("Выйти", logout));
}

async function addToCart(id) {
  if (!user) return go("#/login");
  await api("/cart/items", "POST", { product_id: id, quantity: 1 });
  message.textContent = "Товар добавлен в корзину";
}

const stockText = (p) => (p.stock ? `В наличии: ${p.stock}` : "Нет в наличии");
const buyButton = (p) => button("В корзину", () => addToCart(p.id), p.stock === 0);

async function catalogPage() {
  const query = new URLSearchParams({ search: filter.search });
  if (filter.category) query.set("category_id", filter.category);
  const [categories, products] = await Promise.all([api("/categories"), api("/products?" + query)]);
  const search = el("input", { placeholder: "Название товара", value: filter.search });
  const select = el("select", {}, el("option", { value: "" }, "Все категории"),
    ...categories.map((c) => el("option", { value: c.id }, c.name)));
  select.value = filter.category;
  const bar = form("Найти", [search, select], async () => {
    filter.search = search.value;
    filter.category = select.value;
    await render();
  });
  bar.className = "bar";
  const cards = products.map((p) => el("article", { className: "card" },
    el("h3", {}, link("#/product/" + p.id, p.name)), price(p.price),
    el("p", {}, stockText(p)), buyButton(p)));
  return [bar, cards.length ? el("div", { className: "grid" }, ...cards) : el("p", {}, "Ничего не найдено")];
}

async function productPage(id) {
  const p = await api("/products/" + id);
  return [el("h1", {}, p.name), price(p.price), el("p", {}, p.description),
    el("p", {}, stockText(p)), buyButton(p)];
}

async function loginPage() {
  const email = el("input", {
    type: "email", required: true, maxLength: 255, placeholder: "name@mail.com",
    pattern: "[^@\\s]+@[^@\\s]+\\.[^@\\s]+", title: "Например: name@mail.com",
  });
  const password = el("input", {
    type: "password", required: true, minLength: 8, maxLength: 128,
    placeholder: "Пароль (от 8 символов)",
  });

  async function enter(path) {
    const data = await api(path, "POST", { email: email.value, password: password.value });
    localStorage.setItem("token", data.token);
    user = data.user;
    drawNav();
    go("#/");
  }

  const loginForm = form("Войти", [email, password], () => enter("/auth/login"));
  const register = button("Зарегистрироваться", async () => {
    // reportValidity проверяет поля и показывает подсказку у неверного
    if (loginForm.reportValidity()) await enter("/auth/register");
  });

  return [el("h1", {}, "Вход и регистрация"), loginForm, el("p", {}, register)];
}

async function cartPage() {
  const cart = await api("/cart");
  if (!cart.items.length) return [el("h1", {}, "Корзина пуста"), link("#/", "Перейти в каталог")];
  const change = async (path, method, body) => { await api(path, method, body); await render(); };
  const rows = cart.items.map((item) => {
    const path = "/cart/items/" + item.id;
    return el("div", { className: "row" },
      el("b", {}, item.name + (item.available ? "" : " (снят с продажи)")),
      el("span", {}, `${money(item.price)} × ${item.quantity}`),
      el("span", {},
        button("−", () => change(path, "PATCH", { quantity: item.quantity - 1 }), item.quantity === 1), " ",
        button("+", () => change(path, "PATCH", { quantity: item.quantity + 1 }), item.quantity >= item.stock), " ",
        button("Удалить", () => change(path, "DELETE"))));
  });
  return [el("h1", {}, "Корзина"), ...rows, el("h2", {}, "Итого: " + money(cart.total)),
    button("Оформить заказ", async () => go("#/order/" + (await api("/orders", "POST")).id))];
}

async function ordersPage() {
  const orders = await api("/orders");
  const rows = orders.map((o) => el("div", { className: "row" },
    link("#/order/" + o.id, "Заказ № " + o.id),
    el("span", {}, date(o.created_at)),
    el("span", {}, money(o.total))));
  return [el("h1", {}, "Мои заказы"), ...(rows.length ? rows : [el("p", {}, "Заказов пока нет")])];
}

async function orderPage(id) {
  const order = await api("/orders/" + id);
  return [el("h1", {}, "Заказ № " + order.id),
    el("p", {}, "Оформлен: " + date(order.created_at)),
    ...order.items.map((i) => el("div", { className: "row" },
      el("b", {}, i.product_name), el("span", {}, `${money(i.price)} × ${i.quantity}`))),
    el("h2", {}, "Итого: " + money(order.total))];
}

async function adminPage(editId) {
  if (user?.role !== "admin") return [el("p", {}, "Только для администратора")];
  const [categories, products] = await Promise.all([api("/categories"), api("/products")]);
  const current = products.find((p) => p.id === Number(editId));
  const input = (placeholder, type, value) =>
    el("input", { placeholder, type, value: value ?? "", required: true, min: 0 });
  const name = input("Название", "text", current?.name);
  const cost = input("Цена", "number", current?.price);
  cost.step = "0.01";
  const stock = input("Остаток", "number", current?.stock);
  const description = el("textarea", { placeholder: "Описание", value: current?.description ?? "" });
  const category = el("select", {}, ...categories.map((c) => el("option", { value: c.id }, c.name)));
  if (current) category.value = current.category_id;
  const editor = form(current ? "Сохранить" : "Добавить товар", [name, cost, stock, category, description], async () => {
    await api(current ? "/products/" + current.id : "/products", current ? "PUT" : "POST", {
      name: name.value, price: cost.value, stock: Number(stock.value),
      category_id: Number(category.value), description: description.value,
    });
    go("#/admin");
  });
  const rows = products.map((p) => el("div", { className: "row" },
    el("b", {}, p.name), el("span", {}, `${money(p.price)}, остаток ${p.stock}`),
    el("span", {}, link("#/admin/" + p.id, "Изменить"), " ",
      button("Удалить", async () => { await api("/products/" + p.id, "DELETE"); go("#/admin"); }))));
  const deleted = await api("/admin/deleted-products");
  const trash = deleted.map((p) => el("div", { className: "row" },
    el("b", {}, p.name), el("span", {}, money(p.price)),
    button("Восстановить", async () => {
      await api(`/admin/deleted-products/${p.id}/restore`, "POST");
      await render();
    })));
  return [el("h1", {}, current ? "Изменить товар" : "Новый товар"), editor,
    el("h2", {}, "Товары"), ...rows,
    el("h2", {}, "Удалённые"), ...(trash.length ? trash : [el("p", {}, "Пусто")])];
}

const pages = { "": catalogPage, product: productPage, login: loginPage, cart: cartPage,
  orders: ordersPage, order: orderPage, admin: adminPage };
let renderNumber = 0;

async function render() {
  const [, name = "", id] = location.hash.split("/");
  const number = ++renderNumber;
  message.textContent = "";
  app.replaceChildren(el("p", {}, "Загрузка… Первый запрос может занять около минуты."));
  try {
    if (!user && ["cart", "orders", "order"].includes(name)) return go("#/login");
    const content = await (pages[name] || catalogPage)(id);
    if (number === renderNumber) app.replaceChildren(...content); // пока ждали, страницу не сменили
  } catch (error) {
    if (number !== renderNumber) return;
    app.replaceChildren();
    message.textContent = error.message;
  }
}

async function start() {
  if (localStorage.getItem("token")) {
    try { user = await api("/auth/me"); } catch { /* токен просрочен или сервер недоступен */ }
  }
  drawNav();
  window.onhashchange = render;
  render();
}

start();
