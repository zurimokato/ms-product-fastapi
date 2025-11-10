import httpx
import asyncio

BASE = "http://localhost:8000"

async def test_crud_flow():
    async with httpx.AsyncClient(base_url=BASE) as c:
        # Health
        r = await c.get("/health")
        assert r.status_code == 200

        # Create
        r = await c.post("/v1/products", json={"name": "Mouse", "price": 10.5, "stock": 5})
        assert r.status_code == 201
        data = r.json()
        pid = data["id"]

        # Get
        r = await c.get(f"/v1/products/{pid}")
        assert r.status_code == 200

        # List
        r = await c.get("/v1/products?limit=5&offset=0&q=ou")
        assert r.status_code == 200
        page = r.json()
        assert page["total"] >= 1

        # Update
        r = await c.put(f"/v1/products/{pid}", json={"price": 12.0})
        assert r.status_code == 200
        assert r.json()["price"] == 12.0

        # Delete
        r = await c.delete(f"/v1/products/{pid}")
        assert r.status_code == 204

if __name__ == "__main__":
    asyncio.run(test_crud_flow())