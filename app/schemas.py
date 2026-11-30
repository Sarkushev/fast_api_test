"""Схемы данных (pydantic): именно по ним строится документация /docs."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Category = Literal["одежда", "обувь", "аксессуары"]


class Product(BaseModel):
    """Товар магазина."""

    id: int = Field(description="Идентификатор товара", examples=[1])
    name: str = Field(description="Название", examples=["Футболка"])
    price: float = Field(description="Цена в сомах (KGS)", examples=[800.0])
    category: str = Field(description="Категория", examples=["одежда"])
    stock: int = Field(description="Количество на складе", examples=[25])
    in_stock: bool = Field(description="Есть ли товар в наличии (stock > 0)", examples=[True])


class ProductList(BaseModel):
    """Страница списка товаров."""

    total: int = Field(description="Сколько товаров подходит под фильтры (без учёта страницы)")
    limit: int = Field(description="Размер страницы")
    offset: int = Field(description="Сколько товаров пропущено")
    items: list[Product]


class ProductCreate(BaseModel):
    """Данные для создания товара. Лишние поля запрещены."""

    model_config = ConfigDict(extra="forbid")

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    price: Annotated[float, Field(gt=0, le=1_000_000, description="Больше 0, не более 1 000 000")]
    category: Category
    stock: Annotated[int, Field(ge=0, description="Не меньше 0")] = 0


class PriceInfo(BaseModel):
    """Цена товара, пересчитанная по курсу внешнего сервиса."""

    product_id: int
    price_kgs: float
    currency: str = Field(examples=["USD"])
    rate: float = Field(description="Сколько единиц валюты в 1 сомe")
    converted_price: float


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    status: int = Field(examples=[404])
    code: str = Field(examples=["not_found"])
    message: str = Field(examples=["Товар с id=999 не найден"])
    details: list[ErrorDetail] | None = None


class ErrorResponse(BaseModel):
    """Единый формат всех ошибок API."""

    error: ErrorBody
