"""LIST: GET /products — пагинация, фильтры, поиск, ошибки параметров."""
import pytest

BAD_QUERIES = [
    ("limit", "0"), ("limit", "101"), ("limit", "abc"), ("limit", "-5"),
    ("offset", "-1"), ("offset", "x"),
    ("min_price", "-1"), ("max_price", "abc"),
    ("in_stock", "maybe"),
]


def ids(response):
    return [item["id"] for item in response.json()["items"]]


@pytest.mark.positive
class TestListPositive:

    def test_list_returns_200_and_json(self, client):
        """LIST отвечает 200 и возвращает JSON"""
        response = client.get("/products")
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("application/json")

    def test_list_response_structure(self, client):
        """В ответе есть поля total, limit, offset и items"""
        body = client.get("/products").json()
        assert set(body) == {"total", "limit", "offset", "items"}

    def test_default_pagination(self, client):
        """По умолчанию limit=10, offset=0; всего товаров 12"""
        body = client.get("/products").json()
        assert (body["total"], body["limit"], body["offset"]) == (12, 10, 0)
        assert len(body["items"]) == 10

    def test_item_structure_and_types(self, client):
        """Каждый товар содержит id, name, price, category, stock, in_stock нужных типов"""
        item = client.get("/products").json()["items"][0]
        assert set(item) == {"id", "name", "price", "category", "stock", "in_stock"}
        assert isinstance(item["id"], int) and isinstance(item["name"], str)
        assert isinstance(item["price"], float) and isinstance(item["stock"], int)
        assert isinstance(item["in_stock"], bool)

    def test_items_sorted_by_id(self, client):
        """Товары отсортированы по возрастанию id"""
        assert ids(client.get("/products")) == list(range(1, 11))

    def test_limit_changes_page_size(self, client):
        """Параметр limit задаёт размер страницы"""
        body = client.get("/products", params={"limit": 5}).json()
        assert len(body["items"]) == 5 and body["limit"] == 5 and body["total"] == 12

    def test_offset_returns_next_page(self, client):
        """offset=10 возвращает последние два товара"""
        assert ids(client.get("/products", params={"offset": 10})) == [11, 12]

    def test_offset_beyond_total_returns_empty_items(self, client):
        """offset за пределами списка даёт пустой items, но total сохраняется"""
        body = client.get("/products", params={"offset": 12}).json()
        assert body["items"] == [] and body["total"] == 12

    @pytest.mark.parametrize("limit, expected_count", [(1, 1), (100, 12)])
    def test_limit_boundaries(self, client, limit, expected_count):
        """Граничные значения limit: 1 и 100 допустимы"""
        body = client.get("/products", params={"limit": limit}).json()
        assert len(body["items"]) == expected_count

    @pytest.mark.parametrize("category, expected_total",
                             [("одежда", 5), ("обувь", 3), ("аксессуары", 4)])
    def test_filter_by_category(self, client, category, expected_total):
        """Фильтр по категории возвращает только её товары"""
        body = client.get("/products", params={"category": category, "limit": 100}).json()
        assert body["total"] == expected_total
        assert all(item["category"] == category for item in body["items"])

    def test_filter_by_unknown_category_returns_empty_list(self, client):
        """Неизвестная категория даёт пустой список, а не ошибку"""
        response = client.get("/products", params={"category": "игрушки"})
        assert response.status_code == 200
        assert response.json()["total"] == 0 and response.json()["items"] == []

    def test_filter_in_stock_true(self, client):
        """in_stock=true возвращает только товары в наличии"""
        body = client.get("/products", params={"in_stock": "true", "limit": 100}).json()
        assert body["total"] == 9
        assert all(item["in_stock"] for item in body["items"])

    def test_filter_in_stock_false(self, client):
        """in_stock=false возвращает только товары без наличия"""
        assert ids(client.get("/products", params={"in_stock": "false"})) == [3, 5, 10]

    def test_filter_by_min_price(self, client):
        """min_price=5000 оставляет два самых дорогих товара"""
        assert ids(client.get("/products", params={"min_price": 5000})) == [3, 5]

    def test_filter_by_max_price(self, client):
        """max_price=800 включает границу (цена 800 входит)"""
        assert ids(client.get("/products", params={"max_price": 800})) == [1, 9, 10]

    def test_filter_by_price_range(self, client):
        """Диапазон цен 700–1000 включает обе границы"""
        response = client.get("/products", params={"min_price": 700, "max_price": 1000})
        assert ids(response) == [1, 8, 9, 12]

    @pytest.mark.parametrize("query, expected_ids", [("КЕП", [10]), ("пер", [11])])
    def test_search_is_case_insensitive(self, client, query, expected_ids):
        """Поиск по названию не зависит от регистра"""
        assert ids(client.get("/products", params={"search": query})) == expected_ids

    def test_combined_filters(self, client):
        """Фильтры работают вместе: категория, наличие и цена"""
        params = {"category": "одежда", "in_stock": "true"}
        assert ids(client.get("/products", params=params)) == [1, 2, 9, 12]
        params["max_price"] = 1000
        assert ids(client.get("/products", params=params)) == [1, 9, 12]

    def test_total_ignores_pagination(self, client):
        """total считается по всем найденным товарам, а не только по странице"""
        body = client.get("/products", params={"category": "одежда", "limit": 2}).json()
        assert body["total"] == 5 and len(body["items"]) == 2

    def test_unknown_query_parameter_is_ignored(self, client):
        """Неизвестный параметр запроса игнорируется"""
        assert client.get("/products", params={"color": "red"}).status_code == 200


@pytest.mark.negative
class TestListNegative:

    @pytest.mark.parametrize("name, value", BAD_QUERIES)
    def test_invalid_query_returns_422(self, client, name, value):
        """Неверное значение параметра даёт 422 и описание ошибки"""
        response = client.get("/products", params={name: value})
        assert response.status_code == 422
        error = response.json()["error"]
        assert error["code"] == "validation_error"
        assert any(name in detail["field"] for detail in error["details"])

    def test_min_price_greater_than_max_price_returns_400(self, client):
        """min_price больше max_price даёт 400"""
        response = client.get("/products", params={"min_price": 2000, "max_price": 1000})
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "bad_request"
