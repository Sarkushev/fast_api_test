from pydantic import BaseModel
from typing import List, Optional

class Product(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    quantity: int

class Order(BaseModel):
    id: int
    product_id: int
    quantity: int
    total_price: float

class User(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None

class ShopAPIResponse(BaseModel):
    success: bool
    data: Optional[List[Product]] = None
    message: Optional[str] = None