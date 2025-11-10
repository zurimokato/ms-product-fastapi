from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.product_repo_postgres import ProductRepoPostgres
from app.application.usecases.products import ProductService

router = APIRouter()

class ProductCreateDTO(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    price: float = Field(ge=0)
    stock: int = Field(ge=0, default=0)

class ProductUpdateDTO(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    active: bool | None = Field(default=True)

class ProductReadDTO(ProductCreateDTO):
    id: int | None

class Page(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ProductReadDTO]

def get_service(session: AsyncSession = Depends(get_session)) -> ProductService:
    repo = ProductRepoPostgres(session)
    return ProductService(repo)

@router.get("/products", response_model=Page)
async def list_products(
    q: str | None = Query(default=None, description="search by name"),
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    svc: ProductService = Depends(get_service),
):
    total, items = await svc.list(q=q, limit=limit, offset=offset)
    return Page(
        total=total,
        limit=limit,
        offset=offset,
        items=[ProductReadDTO(id=i.id, name=i.name, price=i.price, stock=i.stock) for i in items],
    )

@router.post("/products", response_model=ProductReadDTO, status_code=201)
async def create_product(dto: ProductCreateDTO, svc: ProductService = Depends(get_service)):
    p = await svc.create(dto.name, dto.price, dto.stock)
    return ProductReadDTO(id=p.id, name=p.name, price=p.price, stock=p.stock)

@router.get("/products/{pid}", response_model=ProductReadDTO)
async def get_product(pid: int, svc: ProductService = Depends(get_service)):
    p = await svc.get(pid)
    if not p:
        raise HTTPException(404, "Product not found")
    return ProductReadDTO(id=p.id, name=p.name, price=p.price, stock=p.stock)

@router.put("/products/{pid}", response_model=ProductReadDTO)
async def update_product(pid: int, dto: ProductUpdateDTO, svc: ProductService = Depends(get_service)):
    p = await svc.update(pid, dto.name, dto.price, dto.stock,dto.active)
    if not p:
        raise HTTPException(404, "Product not found")
    return ProductReadDTO(id=p.id, name=p.name, price=p.price, stock=p.stock)

@router.delete("/products/{pid}", status_code=204)
async def delete_product(pid: int, svc: ProductService = Depends(get_service)):
    await svc.delete(pid)
    return None