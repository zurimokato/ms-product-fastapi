from dataclasses import dataclass
from sqlalchemy import DateTime

@dataclass(slots=True)
class Product:
    id: int | None
    name: str
    price: float
    stock: int
    active: bool
    created_at: DateTime | None = None
    updated_at: DateTime | None = None