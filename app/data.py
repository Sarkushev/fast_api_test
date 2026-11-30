"""Хранилище товаров в памяти (вместо базы данных).

Функции обращаются к модулю во время выполнения, поэтому в тестах их можно подменить,
чтобы смоделировать внутреннюю ошибку сервера.
"""
from copy import deepcopy

SEED = [
    {"id": 1, "name": "Футболка", "price": 800.0, "category": "одежда", "stock": 25},
    {"id": 2, "name": "Джинсы", "price": 2500.0, "category": "одежда", "stock": 10},
    {"id": 3, "name": "Куртка", "price": 6000.0, "category": "одежда", "stock": 0},
    {"id": 4, "name": "Кроссовки", "price": 4500.0, "category": "обувь", "stock": 8},
    {"id": 5, "name": "Ботинки", "price": 7000.0, "category": "обувь", "stock": 0},
    {"id": 6, "name": "Сандалии", "price": 1200.0, "category": "обувь", "stock": 15},
    {"id": 7, "name": "Рюкзак", "price": 3000.0, "category": "аксессуары", "stock": 12},
    {"id": 8, "name": "Ремень", "price": 900.0, "category": "аксессуары", "stock": 30},
    {"id": 9, "name": "Шапка", "price": 700.0, "category": "одежда", "stock": 40},
    {"id": 10, "name": "Кепка", "price": 600.0, "category": "аксессуары", "stock": 0},
    {"id": 11, "name": "Перчатки", "price": 1100.0, "category": "аксессуары", "stock": 20},
    {"id": 12, "name": "Шарф", "price": 950.0, "category": "одежда", "stock": 18},
]

_products = deepcopy(SEED)


def reset():
    """Возвращает данные к начальному состоянию (используется в тестах)."""
    global _products
    _products = deepcopy(SEED)


def list_products():
    """Все товары, по возрастанию id."""
    return [dict(p) for p in sorted(_products, key=lambda p: p["id"])]


def get_product(product_id):
    """Товар по id или None."""
    for product in _products:
        if product["id"] == product_id:
            return dict(product)
    return None


def name_exists(name):
    """Есть ли товар с таким названием (без учёта регистра)."""
    return any(p["name"].casefold() == name.casefold() for p in _products)


def add_product(fields):
    """Добавляет товар и возвращает его с новым id."""
    new_id = max((p["id"] for p in _products), default=0) + 1
    product = {"id": new_id, **fields}
    _products.append(product)
    return dict(product)
