from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.instrumentation.metrics import setup_metrics
from app.adapters.http.routers.products import router as products_router
from app.adapters.http.routers.categories import router as categories_router

settings = get_settings()

app = FastAPI(title=settings.APP_NAME)

origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.APP_NAME}

app.include_router(products_router, prefix="/v1", tags=["products"])
app.include_router(categories_router, prefix="/v1", tags=["categories"])

setup_metrics(app)