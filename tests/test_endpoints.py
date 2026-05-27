import pytest
import asyncio
from httpx import AsyncClient
from app.main import app

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_register_and_login(client):
    # Регистрация
    resp = await client.post("/auth/register", json={"username": "testuser", "password": "testpass"})
    assert resp.status_code == 200

    # Логин
    resp = await client.post("/auth/login", json={"username": "testuser", "password": "testpass"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    # Получить задачи без токена
    resp = await client.get("/todos/")
    assert resp.status_code == 401

    # Получить с токеном
    resp = await client.get("/todos/", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200