from typing import Sequence
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func
from app.domain.models.category import Category
from app.domain.repositories.category_repository import CategoryRepository
from app.infrastructure.db.models import CategoryORM

class CategoryRepoPostgres(CategoryRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, row: CategoryORM) -> Category:
        return Category(
            id=row.id, name=row.name, description=row.description,
            created_at=row.created_at, updated_at=row.updated_at
        )

    async def list(self, q: str | None, limit: int, offset: int) -> Sequence[Category]:
        stmt = select(CategoryORM).order_by(CategoryORM.id).limit(limit).offset(offset)
        if q:
            stmt = select(CategoryORM).where(CategoryORM.name.ilike(f"%{q}%")).order_by(CategoryORM.id).limit(limit).offset(offset)
        res = await self.session.execute(stmt)
        return [self._to_domain(r) for r in res.scalars().all()]

    async def count(self, q: str | None) -> int:
        stmt = select(func.count(CategoryORM.id))
        if q:
            stmt = select(func.count(CategoryORM.id)).where(CategoryORM.name.ilike(f"%{q}%"))
        res = await self.session.execute(stmt)
        return int(res.scalar_one())

    async def get(self, id: int) -> Category | None:
        obj = await self.session.get(CategoryORM, id)
        return self._to_domain(obj) if obj else None

    async def create(self, c: Category) -> Category:
        obj = CategoryORM(name=c.name, description=c.description)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return self._to_domain(obj)

    async def update(self, id: int, c: Category) -> Category | None:
        obj = await self.session.get(CategoryORM, id)
        if not obj:
            return None
        obj.name = c.name or obj.name
        obj.description = c.description if c.description is not None else obj.description
        await self.session.commit()
        await self.session.refresh(obj)
        return self._to_domain(obj)

    async def delete(self, id: int) -> bool:
        await self.session.execute(delete(CategoryORM).where(CategoryORM.id == id))
        await self.session.commit()
        return True