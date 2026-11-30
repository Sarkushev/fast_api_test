"""Shop API: магазин. LIST/DETAIL товаров, создание товара, цена в валюте.

Документация создаётся автоматически: Swagger UI на /docs, ReDoc на /redoc,
схема OpenAPI на /openapi.json.
"""
from typing import Annotated

from fastapi import FastAPI, Path, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import data as repo
from . import rates
from .errors import ApiError
from .schemas import ErrorResponse, PriceInfo, Product, ProductCreate, ProductList

app = FastAPI(
    title="Shop API",
    version="1.0.0",
    description="Учебный API магазина: список и карточка товара, создание товара, "
                "цена в валюте по курсу внешнего сервиса. Все ошибки возвращаются "
                "в едином JSON-формате.",
)


# ----------------------------- обработка ошибок -----------------------------

def error_response(status, code, message, details=None, headers=None):
    body = {"status": status, "code": code, "message": message}
    if details is not None:
        body["details"] = details
    return JSONResponse(status_code=status, content={"error": body}, headers=headers)


HTTP_CODES = {400: "bad_request", 404: "not_found", 405: "method_not_allowed",
              409: "conflict"}


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    """Наши собственные ошибки: 400, 404, 409, 502, 503, 504."""
    return error_response(exc.status, exc.code, exc.message)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    """Ошибки самого фреймворка: несуществующий адрес (404), неверный метод (405)."""
    code = HTTP_CODES.get(exc.status_code, "http_error")
    return error_response(exc.status_code, code, str(exc.detail),
                          headers=getattr(exc, "headers", None))


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    """Неверные параметры или тело запроса: 422 со списком проблемных полей."""
    details = [
        {"field": ".".join(str(part) for part in err["loc"]), "message": err["msg"]}
        for err in exc.errors()
    ]
    return error_response(422, "validation_error", "Некорректные данные запроса", details)


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    """Любая непредвиденная ошибка сервера: 500 без технических подробностей."""
    return error_response(500, "internal_error", "Внутренняя ошибка сервера")


def errors(*codes):
    """Описание кодов ошибок для документации (отображается в Swagger UI)."""
    descriptions = {
        400: "Некорректный запрос",
        404: "Не найдено",
        409: "Конфликт данных",
        422: "Ошибка валидации параметров",
        500: "Внутренняя ошибка сервера",
        502: "Внешний сервис вернул некорректный ответ",
        503: "Внешний сервис недоступен",
        504: "Внешний сервис не ответил вовремя",
    }
    return {code: {"model": ErrorResponse, "description": descriptions[code]} for code in codes}


# ----------------------------------- адреса ---------------------------------

@app.get("/health", summary="Проверка работы сервиса", tags=["service"])
def health():
    return {"status": "ok"}


@app.get("/products", response_model=ProductList, tags=["products"],
         summary="LIST: список товаров",
         responses=errors(400, 422, 500))
def list_products(
    category: Annotated[str | None, Query(description="Категория: одежда, обувь, аксессуары")] = None,
    min_price: Annotated[float | None, Query(ge=0, description="Минимальная цена")] = None,
    max_price: Annotated[float | None, Query(ge=0, description="Максимальная цена")] = None,
    in_stock: Annotated[bool | None, Query(description="Только товары в наличии (true) или без наличия (false)")] = None,
    search: Annotated[str | None, Query(max_length=100, description="Поиск по названию, регистр не важен")] = None,
    limit: Annotated[int, Query(ge=1, le=100, description="Размер страницы, от 1 до 100")] = 10,
    offset: Annotated[int, Query(ge=0, description="Сколько товаров пропустить")] = 0,
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise ApiError("min_price не может быть больше max_price", status=400, code="bad_request")

    items = repo.list_products()
    if category:
        items = [p for p in items if p["category"].casefold() == category.casefold()]
    if min_price is not None:
        items = [p for p in items if p["price"] >= min_price]
    if max_price is not None:
        items = [p for p in items if p["price"] <= max_price]
    if in_stock is not None:
        items = [p for p in items if (p["stock"] > 0) == in_stock]
    if search:
        items = [p for p in items if search.casefold() in p["name"].casefold()]

    page = items[offset:offset + limit]
    return {
        "total": len(items),
        "limit": limit,
        "offset": offset,
        "items": [_with_stock_flag(p) for p in page],
    }


@app.get("/products/{product_id}", response_model=Product, tags=["products"],
         summary="DETAIL: карточка товара",
         responses=errors(404, 422, 500))
def get_product(product_id: Annotated[int, Path(ge=1, description="Идентификатор товара")]):
    product = repo.get_product(product_id)
    if product is None:
        raise ApiError(f"Товар с id={product_id} не найден", status=404, code="not_found")
    return _with_stock_flag(product)


@app.post("/products", response_model=Product, status_code=201, tags=["products"],
          summary="Создание товара",
          responses=errors(409, 422, 500))
def create_product(payload: ProductCreate, response: Response):
    if repo.name_exists(payload.name):
        raise ApiError(f"Товар «{payload.name}» уже существует", status=409, code="conflict")
    product = repo.add_product(payload.model_dump())
    response.headers["Location"] = f"/products/{product['id']}"
    return _with_stock_flag(product)


@app.get("/products/{product_id}/price", response_model=PriceInfo, tags=["products"],
         summary="Цена товара в валюте (курс берётся у внешнего сервиса)",
         responses=errors(404, 422, 500, 502, 503, 504))
def product_price(
    product_id: Annotated[int, Path(ge=1, description="Идентификатор товара")],
    currency: Annotated[str, Query(pattern=r"^[A-Z]{3}$",
                                   description="Код валюты из трёх заглавных букв, например USD")] = "USD",
):
    product = repo.get_product(product_id)
    if product is None:
        raise ApiError(f"Товар с id={product_id} не найден", status=404, code="not_found")
    rate = rates.fetch_rate(currency)
    return {
        "product_id": product["id"],
        "price_kgs": product["price"],
        "currency": currency,
        "rate": rate,
        "converted_price": round(product["price"] * rate, 2),
    }


def _with_stock_flag(product):
    return {**product, "in_stock": product["stock"] > 0}
