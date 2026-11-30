"""GET /products/{id}/price — работа с внешним сервисом курсов и его ошибками (502, 503, 504)."""
import httpx
import pytest

from app import rates


@pytest.mark.positive
class TestPricePositive:

    def test_price_is_converted_by_rate(self, client, upstream):
        """Цена пересчитывается по курсу: 800 сом * 0.01 = 8.0 USD"""
        response = client.get("/products/1/price")
        assert response.status_code == 200
        assert response.json() == {"product_id": 1, "price_kgs": 800.0, "currency": "USD",
                                   "rate": 0.01, "converted_price": 8.0}

    def test_default_currency_is_usd(self, client, upstream):
        """Если валюта не указана, запрашивается USD"""
        client.get("/products/1/price")
        assert upstream.calls[0]["params"]["symbols"] == "USD"

    @pytest.mark.parametrize("currency", ["USD", "EUR", "RUB"])
    def test_other_currencies(self, client, upstream, currency):
        """Запрошенная валюта передаётся внешнему сервису и попадает в ответ"""
        response = client.get("/products/2/price", params={"currency": currency})
        assert response.status_code == 200
        assert response.json()["currency"] == currency
        assert upstream.calls[0]["params"]["symbols"] == currency

    def test_upstream_is_called_with_timeout(self, client, upstream):
        """Запрос к внешнему сервису выполняется с ограничением по времени"""
        client.get("/products/1/price")
        assert upstream.calls[0]["timeout"] == rates.TIMEOUT > 0


@pytest.mark.negative
class TestPriceNegative:

    def test_product_not_found_returns_404_without_upstream_call(self, client, upstream):
        """Несуществующий товар даёт 404, внешний сервис не вызывается"""
        response = client.get("/products/999/price")
        assert response.status_code == 404
        assert upstream.calls == []

    @pytest.mark.parametrize("currency", ["usd", "US", "USDD", "123", "U$D"])
    def test_invalid_currency_returns_422(self, client, upstream, currency):
        """Код валюты не из трёх заглавных букв даёт 422"""
        response = client.get("/products/1/price", params={"currency": currency})
        assert response.status_code == 422
        assert upstream.calls == []

    @pytest.mark.parametrize("product_id", ["abc", "0", "-1"])
    def test_invalid_product_id_returns_422(self, client, upstream, product_id):
        """Некорректный id товара даёт 422"""
        assert client.get(f"/products/{product_id}/price").status_code == 422

    @pytest.mark.parametrize("exception", [httpx.ReadTimeout("t"), httpx.ConnectTimeout("t")],
                             ids=["read-timeout", "connect-timeout"])
    def test_upstream_timeout_returns_504(self, client, upstream, exception):
        """Внешний сервис не ответил вовремя: 504 Gateway Timeout"""
        upstream.fail_with(exception)
        response = client.get("/products/1/price")
        assert response.status_code == 504
        assert response.json()["error"]["code"] == "gateway_timeout"

    @pytest.mark.parametrize("exception", [httpx.ConnectError("refused"), httpx.ReadError("reset")],
                             ids=["connect-error", "read-error"])
    def test_upstream_unreachable_returns_503(self, client, upstream, exception):
        """Нет соединения с внешним сервисом: 503 Service Unavailable"""
        upstream.fail_with(exception)
        response = client.get("/products/1/price")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "service_unavailable"

    @pytest.mark.parametrize("status", [500, 502, 503, 504])
    def test_upstream_server_error_returns_502(self, client, upstream, status):
        """Внешний сервис ответил ошибкой 5xx: наш ответ 502 Bad Gateway"""
        upstream.respond(status=status, json={"detail": "error"})
        response = client.get("/products/1/price")
        assert response.status_code == 502
        assert response.json()["error"]["code"] == "bad_gateway"

    @pytest.mark.parametrize("status", [400, 401, 404, 429])
    def test_upstream_client_error_returns_502(self, client, upstream, status):
        """Внешний сервис ответил ошибкой 4xx: для нашего клиента это тоже 502"""
        upstream.respond(status=status, json={"detail": "error"})
        assert client.get("/products/1/price").status_code == 502

    def test_upstream_invalid_json_returns_502(self, client, upstream):
        """Внешний сервис вернул не JSON: 502"""
        upstream.respond(status=200, content=b"not json at all")
        assert client.get("/products/1/price").status_code == 502

    @pytest.mark.parametrize("body", [{}, {"rates": {}}, {"rates": {"EUR": 0.01}}, {"rates": []}],
                             ids=["empty-object", "empty-rates", "other-currency", "rates-not-object"])
    def test_upstream_response_without_requested_rate_returns_502(self, client, upstream, body):
        """В ответе нет нужного курса: 502"""
        upstream.respond(status=200, json=body)
        assert client.get("/products/1/price").status_code == 502

    @pytest.mark.parametrize("bad_rate", [0, -1, "abc", None], ids=["zero", "negative", "text", "null"])
    def test_upstream_bad_rate_returns_502(self, client, upstream, bad_rate):
        """Курс равен нулю, отрицателен или не число: 502"""
        upstream.respond(status=200, json={"rates": {"USD": bad_rate}})
        assert client.get("/products/1/price").status_code == 502

    def test_gateway_error_message_has_no_technical_details(self, client, upstream):
        """Сообщение об ошибке 502/503/504 не раскрывает внутренние подробности"""
        for exception in (httpx.ConnectError("secret-host:9000"), httpx.ReadTimeout("secret-timeout")):
            upstream.fail_with(exception)
            text = client.get("/products/1/price").text
            assert "secret" not in text and "Traceback" not in text

    def test_other_endpoints_work_after_upstream_failure(self, client, upstream):
        """После ошибки внешнего сервиса остальные адреса продолжают работать"""
        upstream.fail_with(httpx.ConnectError("refused"))
        assert client.get("/products/1/price").status_code == 503
        assert client.get("/products").status_code == 200

    def test_unexpected_exception_returns_500(self, client, upstream):
        """Непредвиденное исключение при работе с курсами даёт 500 без подробностей"""
        upstream.fail_with(RuntimeError("boom"))
        response = client.get("/products/1/price")
        assert response.status_code == 500
        assert response.json()["error"]["code"] == "internal_error"
        assert "boom" not in response.text
