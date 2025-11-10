from typing import Sequence
from app.domain.models.product import Product
from app.domain.repositories.product_repo import ProductRepository

class ProductService:
    def __init__(self, repo: ProductRepository):
        self.repo = repo

    async def list(self, q: str | None, limit: int = 20, offset: int = 0) -> tuple[int, Sequence[Product]]:
        total = await self.repo.count(q)
        items = await self.repo.list(q, limit, offset)
        return total, items

    async def get(self, id: int) -> Product | None:
        return await self.repo.get(id)

    async def create(self, name: str, price: float, stock: int = 0,active: bool = True) -> Product:
        return await self.repo.create(Product(id=None, name=name, price=price, stock=stock, active=active))

    async def update(self, id: int, name: str | None, price: float | None, stock: int | None,active: bool |None) -> Product | None:
        current = await self.repo.get(id)
        if not current:
            return None
        return await self.repo.update(id, Product(id=id, name=name or current.name, price=price if price is not None else current.price, stock=stock if stock is not None else current.stock,active=active if active is not None else current.active))

    async def delete(self, id: int) -> bool:
        return await self.repo.delete(id)