# Products Microservice (FastAPI + Postgres, Hexagonal)

## **Características**

- Async FastAPI + SQLAlchemy 2.x
- Alembic migrations
- DDD/Hexagonal (domain, application/usecases, infrastructure, adapters/http)
- Paginación + búsqueda
- Healthcheck `/health` y métricas Prometheus `/metrics`

## Cómo correr

1. Copia `.env.example` a `.env` y ajusta credenciales.
2. `docker compose up --build`
3. Alembic corre automáticamente en el arranque (`alembic upgrade head`).
**Endpoints**

- `GET  /health`
- `GET  /metrics`
- `GET  /v1/products?q=&limit=&offset=`
- `POST /v1/products` { name, price, stock }
- `GET  /v1/products/{id}`
- `PUT  /v1/products/{id}` { name?, price?, stock? }
- `DELETE /v1/products/{id}`
**Docs**

- Swagger: `http://localhost:8000/docs`

## Desarrollo local sin Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DB_HOST=localhost DB_USER=app DB_PASS=secret DB_NAME=products
# Levanta Postgres y crea DB/usuario antes de continuar
alembic upgrade head
uvicorn app.main:app --reload
