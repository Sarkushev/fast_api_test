"""Обработка ошибок: 404, 405, 422, 500 и единый формат ответа."""
import pytest

from app import data


@pytest.mark.positive
class TestServiceHealth:

    def test_health_returns_ok(self, client):
        """GET /health возвращает 200 и status=ok"""
        response = client.get("/health")
        assert response.status_code == 200 and response.json() == {"status": "ok"}


@pytest.mark.negative
class TestClientErrors:

    @pytest.mark.parametrize("path", ["/nope", "/products/1/unknown", "/api/products"])
    def test_unknown_path_returns_404_json(self, client, path):
        """Несуществующий адрес даёт 404 в JSON-формате API"""
        response = client.get(path)
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "not_found"

    @pytest.mark.parametrize("method, path", [
        ("DELETE", "/products"), ("PATCH", "/products"), ("PUT", "/products/1"),
        ("POST", "/products/1"), ("DELETE", "/products/1"), ("POST", "/health"),
    ])
    def test_method_not_allowed_returns_405(self, client, method, path):
        """Неразрешённый метод даёт 405 и заголовок Allow"""
        response = client.request(method, path)
        assert response.status_code == 405
        assert response.json()["error"]["code"] == "method_not_allowed"
        assert "allow" in response.headers

    def test_validation_error_details_name_the_field(self, client):
        """В 422 указано, какое именно поле неверно"""
        details = client.get("/products", params={"limit": 0}).json()["error"]["details"]
        assert details[0]["field"] == "query.limit"

    @pytest.mark.parametrize("method, path, status", [
        ("GET", "/products/999", 404),
        ("GET", "/nope", 404),
        ("GET", "/products/abc", 422),
        ("GET", "/products?limit=0", 422),
        ("POST", "/products", 422),
        ("DELETE", "/products", 405),
    ])
    def test_all_errors_share_one_structure(self, client, method, path, status):
        """Все ошибки имеют один формат: error.status, error.code, error.message"""
        response = client.request(method, path)
        assert response.status_code == status
        assert response.headers["content-type"].startswith("application/json")
        body = response.json()
        assert set(body) == {"error"}
        assert body["error"]["status"] == status
        assert body["error"]["code"] and body["error"]["message"]


@pytest.mark.negative
class TestServerErrors:

    def test_internal_error_on_list_returns_500(self, client, monkeypatch):
        """Сбой хранилища при LIST даёт 500 в JSON и не раскрывает причину"""
        def broken():
            raise RuntimeError("secret database password")
        monkeypatch.setattr(data, "list_products", broken)
        response = client.get("/products")
        assert response.status_code == 500
        assert response.json()["error"]["code"] == "internal_error"
        assert "secret" not in response.text and "Traceback" not in response.text

    def test_internal_error_on_detail_returns_500(self, client, monkeypatch):
        """Сбой хранилища при DETAIL даёт 500"""
        def broken(product_id):
            raise RuntimeError("storage is down")
        monkeypatch.setattr(data, "get_product", broken)
        assert client.get("/products/1").status_code == 500

    def test_internal_error_on_create_returns_500(self, client, monkeypatch):
        """Сбой хранилища при создании товара даёт 500"""
        def broken(fields):
            raise RuntimeError("disk full")
        monkeypatch.setattr(data, "add_product", broken)
        payload = {"name": "Носки", "price": 150, "category": "одежда"}
        assert client.post("/products", json=payload).status_code == 500

    def test_service_recovers_after_internal_error(self, client, monkeypatch):
        """После внутренней ошибки сервис продолжает отвечать"""
        def broken():
            raise RuntimeError("temporary failure")
        with monkeypatch.context() as patch:
            patch.setattr(data, "list_products", broken)
            assert client.get("/products").status_code == 500
        assert client.get("/products").status_code == 200

    def test_internal_error_response_is_json(self, client, monkeypatch):
        """Ответ 500 имеет JSON-формат, а не HTML-заглушку"""
        def broken():
            raise RuntimeError("x")
        monkeypatch.setattr(data, "list_products", broken)
        response = client.get("/products")
        assert response.headers["content-type"].startswith("application/json")
        assert response.json()["error"]["status"] == 500
