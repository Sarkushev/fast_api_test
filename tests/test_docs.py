"""Автоматическая документация API: Swagger UI, ReDoc и схема OpenAPI."""
import pytest


@pytest.fixture
def schema(client):
    return client.get("/openapi.json").json()


@pytest.mark.positive
class TestDocumentation:

    def test_swagger_ui_is_available(self, client):
        """Страница Swagger UI (/docs) открывается"""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "swagger" in response.text.lower()

    def test_redoc_is_available(self, client):
        """Страница ReDoc (/redoc) открывается"""
        assert client.get("/redoc").status_code == 200

    def test_openapi_schema_is_available(self, client):
        """Схема OpenAPI (/openapi.json) доступна и содержит название API"""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        assert response.json()["info"]["title"] == "Shop API"

    def test_list_and_detail_are_documented(self, schema):
        """В документации описаны LIST (/products) и DETAIL (/products/{product_id})"""
        assert "get" in schema["paths"]["/products"]
        assert "get" in schema["paths"]["/products/{product_id}"]

    def test_list_query_parameters_are_documented(self, schema):
        """Описаны все параметры LIST: фильтры, поиск и пагинация"""
        names = {p["name"] for p in schema["paths"]["/products"]["get"]["parameters"]}
        assert names == {"category", "min_price", "max_price", "in_stock", "search", "limit", "offset"}

    @pytest.mark.parametrize("path, expected_codes", [
        ("/products", {"200", "400", "422", "500"}),
        ("/products/{product_id}", {"200", "404", "422", "500"}),
        ("/products/{product_id}/price", {"200", "404", "422", "500", "502", "503", "504"}),
    ])
    def test_error_responses_are_documented(self, schema, path, expected_codes):
        """В документации перечислены коды ошибок для каждого адреса"""
        codes = set(schema["paths"][path]["get"]["responses"])
        assert expected_codes <= codes

    def test_create_documents_201_and_conflict(self, schema):
        """Для создания товара описаны ответы 201, 409 и 422"""
        codes = set(schema["paths"]["/products"]["post"]["responses"])
        assert {"201", "409", "422"} <= codes
