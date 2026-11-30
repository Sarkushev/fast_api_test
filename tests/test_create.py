"""POST /products — создание товара: корректные и некорректные данные."""
import pytest


def valid(**overrides):
    payload = {"name": "Носки", "price": 150.0, "category": "одежда", "stock": 50}
    payload.update(overrides)
    return payload


@pytest.mark.positive
class TestCreatePositive:

    def test_create_returns_201_and_product(self, client):
        """Создание возвращает 201, новый id и заголовок Location"""
        response = client.post("/products", json=valid())
        assert response.status_code == 201
        assert response.json() == {"id": 13, "name": "Носки", "price": 150.0,
                                   "category": "одежда", "stock": 50, "in_stock": True}
        assert response.headers["location"] == "/products/13"

    def test_created_product_is_available_in_detail(self, client):
        """Созданный товар открывается через DETAIL"""
        client.post("/products", json=valid())
        assert client.get("/products/13").status_code == 200

    def test_created_product_increases_total(self, client):
        """После создания total в списке равен 13"""
        client.post("/products", json=valid())
        assert client.get("/products").json()["total"] == 13

    def test_zero_stock_means_out_of_stock(self, client):
        """При stock=0 товар создаётся с in_stock=false"""
        body = client.post("/products", json=valid(stock=0)).json()
        assert body["in_stock"] is False

    def test_default_stock_is_zero(self, client):
        """Если stock не передан, он равен 0"""
        payload = valid()
        del payload["stock"]
        assert client.post("/products", json=payload).json()["stock"] == 0

    def test_name_is_stripped(self, client):
        """Пробелы по краям названия обрезаются"""
        assert client.post("/products", json=valid(name="  Носки  ")).json()["name"] == "Носки"

    @pytest.mark.parametrize("overrides", [
        {"name": "а"}, {"name": "а" * 100}, {"price": 0.01}, {"price": 1_000_000}, {"stock": 0},
    ], ids=["name-1", "name-100", "price-0.01", "price-1000000", "stock-0"])
    def test_boundary_values_are_accepted(self, client, overrides):
        """Граничные допустимые значения принимаются"""
        assert client.post("/products", json=valid(**overrides)).status_code == 201


INVALID_PAYLOADS = {
    "empty-name": valid(name=""),
    "name-101-chars": valid(name="а" * 101),
    "whitespace-name": valid(name="   "),
    "price-zero": valid(price=0),
    "price-negative": valid(price=-5),
    "price-text": valid(price="abc"),
    "price-too-big": valid(price=1_000_001),
    "unknown-category": valid(category="игрушки"),
    "stock-negative": valid(stock=-1),
    "stock-fraction": valid(stock=1.5),
    "stock-text": valid(stock="много"),
    "extra-field": valid(color="red"),
    "missing-name": {"price": 150.0, "category": "одежда"},
    "missing-price": {"name": "Носки", "category": "одежда"},
    "missing-category": {"name": "Носки", "price": 150.0},
    "empty-object": {},
}


@pytest.mark.negative
class TestCreateNegative:

    @pytest.mark.parametrize("payload", list(INVALID_PAYLOADS.values()), ids=list(INVALID_PAYLOADS.keys()))
    def test_invalid_data_returns_422(self, client, payload):
        """Некорректные данные дают 422 и список проблемных полей"""
        response = client.post("/products", json=payload)
        assert response.status_code == 422
        error = response.json()["error"]
        assert error["code"] == "validation_error" and error["details"]

    @pytest.mark.parametrize("payload", list(INVALID_PAYLOADS.values()), ids=list(INVALID_PAYLOADS.keys()))
    def test_invalid_data_does_not_create_product(self, client, payload):
        """После отклонённого запроса новых товаров нет"""
        client.post("/products", json=payload)
        assert client.get("/products").json()["total"] == 12

    def test_duplicate_name_returns_409(self, client):
        """Товар с уже существующим названием (регистр не важен) даёт 409"""
        response = client.post("/products", json=valid(name="футболка"))
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "conflict"
        assert client.get("/products").json()["total"] == 12

    def test_malformed_json_returns_422(self, client):
        """Сломанный JSON в теле запроса даёт 422"""
        response = client.post("/products", content=b"{bad json",
                               headers={"Content-Type": "application/json"})
        assert response.status_code == 422

    def test_missing_body_returns_422(self, client):
        """Запрос без тела даёт 422"""
        assert client.post("/products").status_code == 422
