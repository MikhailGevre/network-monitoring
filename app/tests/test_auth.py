import pytest
from httpx import AsyncClient

from app.service.user_service import UserService


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, db_session):
    user_service = UserService(db_session)
    await user_service.create_user({
        "login": "testuser",
        "password": "testpass123",
        "fio": "Test User",
    })
    await db_session.commit()

    response = await client.post("/auth/login", json={
        "login": "testuser",
        "password": "testpass123",
    })

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    response = await client.post("/auth/login", json={
        "login": "wronguser",
        "password": "wrongpass",
    })

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me(auth_client: AsyncClient):
    response = await auth_client.get("/auth/me")

    assert response.status_code == 200
    data = response.json()
    assert data["login"] == "testuser"
    assert "password_hash" not in data