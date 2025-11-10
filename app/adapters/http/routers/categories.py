from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.category_repo_postgres import CategoryRepoPostgres
from app.application.usecases.categories import CategoryService

router = APIRouter()

class CategoryCreateDTO(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=255)

class CategoryUpdateDTO(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=255)

class CategoryReadDTO(CategoryCreateDTO):
    id: int

class Page(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[CategoryReadDTO]

async def get_service(session: AsyncSession = Depends(get_session)) -> CategoryService:
    repo = CategoryRepoPostgres(session)
    return CategoryService(repo)

@router.get("/categories", response_model=Page)
async def list_categories(
    q: str | None = Query(default=None, description="search by name"),
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    svc: CategoryService = Depends(get_service),
):
    total, items = await svc.list(q=q, limit=limit, offset=offset)
    return Page(total=total, limit=limit, offset=offset, items=[CategoryReadDTO(id=i.id, name=i.name, description=i.description) for i in items])

@router.post("/categories", response_model=CategoryReadDTO, status_code=201)
async def create_category(dto: CategoryCreateDTO, svc: CategoryService = Depends(get_service)):
    c = await svc.create(dto.name, dto.description)
    return CategoryReadDTO(id=c.id, name=c.name, description=c.description)

@router.get("/categories/{cid}", response_model=CategoryReadDTO)
async def get_category(cid: int, svc: CategoryService = Depends(get_service)):
    c = await svc.get(cid)
    if not c:
        raise HTTPException(404, "Category not found")
    return CategoryReadDTO(id=c.id, name=c.name, description=c.description)

@router.put("/categories/{cid}", response_model=CategoryReadDTO)
async def update_category(cid: int, dto: CategoryUpdateDTO, svc: CategoryService = Depends(get_service)):
    c = await svc.update(cid, dto.name, dto.description)
    if not c:
        raise HTTPException(404, "Category not found")
    return CategoryReadDTO(id=c.id, name=c.name, description=c.description)

@router.delete("/categories/{cid}", status_code=204)
async def delete_category(cid: int, svc: CategoryService = Depends(get_service)):
    await svc.delete(cid)
    return None