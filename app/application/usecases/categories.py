from typing import Sequence
from app.domain.models.category import Category
from app.domain.repositories.category_repository import CategoryRepository

class CategoryService:
    def __init__(self, repo: CategoryRepository):
        self.repo = repo

    async def list(self, q: str | None, limit: int = 20, offset: int = 0) -> tuple[int, Sequence[Category]]:
        total = await self.repo.count(q)
        items = await self.repo.list(q, limit, offset)
        return total, items

    async def get(self, id: int) -> Category | None:
        return await self.repo.get(id)

    async def create(self, name: str, description: str | None = None) -> Category:
        return await self.repo.create(Category(id=None, name=name, description=description))

    async def update(self, id: int, name: str | None, description: str | None) -> Category | None:
        current = await self.repo.get(id)
        if not current:
            return None
        return await self.repo.update(id, Category(id=id, name=name or current.name, description=description if description is not None else current.description))

    async def delete(self, id: int) -> bool:
        return await self.repo.delete(id)