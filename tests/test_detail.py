"""DETAIL: GET /products/{id} — карточка товара и ошибки."""
import pytest


@pytest.mark.positive
class TestDetailPositive:

    def test_detail_returns_product(self, client):
        """DETAIL возвращает 200 и все поля товара"""
        response = client.get("/products/1")
        assert response.status_code == 200
        assert response.json() == {"id": 1, "name": "Футболка", "price": 800.0,
                                   "category": "одежда", "stock": 25, "in_stock": True}

    def test_detail_matches_list_item(self, client):
        """Карточка товара совпадает с его записью в списке"""
        listed = next(i for i in client.get("/products", params={"limit": 100}).json()["items"]
                      if i["id"] == 4)
        assert client.get("/products/4").json() == listed

    def test_detail_of_out_of_stock_product(self, client):
        """Товар без наличия: stock равен 0, in_stock равен false"""
        body = client.get("/products/3").json()
        assert body["stock"] == 0 and body["in_stock"] is False

    @pytest.mark.parametrize("product_id", list(range(1, 13)))
    def test_detail_of_every_seed_product(self, client, product_id):
        """Все 12 товаров открываются, id в ответе совпадает с запрошенным"""
        response = client.get(f"/products/{product_id}")
        assert response.status_code == 200
        assert response.json()["id"] == product_id


@pytest.mark.negative
class TestDetailNegative:

    def test_nonexistent_product_returns_404(self, client):
        """Несуществующий товар даёт 404 и понятное сообщение"""
        response = client.get("/products/999")
        assert response.status_code == 404
        error = response.json()["error"]
        assert error["code"] == "not_found" and "999" in error["message"]

    def test_very_large_id_returns_404(self, client):
        """Очень большой id даёт 404, а не ошибку сервера"""
        assert client.get(f"/products/{10 ** 12}").status_code == 404

    @pytest.mark.parametrize("bad_id", ["abc", "1.5", "0", "-1"])
    def test_invalid_id_returns_422(self, client, bad_id):
        """id не из положительных целых чисел даёт 422"""
        response = client.get(f"/products/{bad_id}")
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "validation_error"

    def test_error_body_structure(self, client):
        """Тело ошибки содержит status, code и message"""
        error = client.get("/products/999").json()["error"]
        assert error["status"] == 404
        assert set(error) >= {"status", "code", "message"}

    def test_post_to_detail_is_not_allowed(self, client):
        """POST на адрес карточки даёт 405"""
        assert client.post("/products/1").status_code == 405
