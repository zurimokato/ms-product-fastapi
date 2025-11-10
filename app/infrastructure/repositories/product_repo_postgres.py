from typing import Sequence
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func
from app.domain.models.product import Product
from app.domain.repositories.product_repo import ProductRepository
from app.infrastructure.db.models import ProductORM

class ProductRepoPostgres(ProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, row: ProductORM) -> Product:
        return Product(
            id=row.id, name=row.name, price=row.price, stock=row.stock,active=row.active,
            created_at=row.created_at, updated_at=row.updated_at
        )

    async def list(self, q: str | None, limit: int, offset: int) -> Sequence[Product]:
        stmt = select(ProductORM).order_by(ProductORM.id).limit(limit).offset(offset)
        if q:
            stmt = select(ProductORM).where(ProductORM.name.ilike(f"%{q}%")).order_by(ProductORM.id).limit(limit).offset(offset)
        res = await self.session.execute(stmt)
        return [self._to_domain(r) for r in res.scalars().all()]

    async def count(self, q: str | None) -> int:
        stmt = select(func.count(ProductORM.id))
        if q:
            from sqlalchemy import literal_column
            stmt = select(func.count(ProductORM.id)).where(ProductORM.name.ilike(f"%{q}%"))
        res = await self.session.execute(stmt)
        return int(res.scalar_one())

    async def get(self, id: int) -> Product | None:
        obj = await self.session.get(ProductORM, id)
        return self._to_domain(obj) if obj else None

    async def create(self, p: Product) -> Product:
        obj = ProductORM(name=p.name, price=p.price, stock=p.stock)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return self._to_domain(obj)

    async def update(self, id: int, p: Product) -> Product | None:
        obj = await self.session.get(ProductORM, id)
        if not obj:
            return None
        obj.name = p.name or obj.name
        obj.price = p.price if p.price is not None else obj.price
        obj.stock = p.stock if p.stock is not None else obj.stock
        obj.active = p.active if p.active is not None else obj.active
        await self.session.commit()
        await self.session.refresh(obj)
        return self._to_domain(obj)

    async def delete(self, id: int) -> bool:
        await self.session.execute(delete(ProductORM).where(ProductORM.id == id))
        await self.session.commit()
        return True