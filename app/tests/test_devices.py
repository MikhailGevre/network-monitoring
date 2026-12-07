import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_device(auth_client: AsyncClient):
    response = await auth_client.post("/devices", json={
        "ip_address": "127.0.0.1",
        "description": "Test Device",
        "poll_interval": 30,
    })

    assert response.status_code == 201
    data = response.json()
    assert data["ip_address"] == "127.0.0.1"
    assert "uuid" in data


@pytest.mark.asyncio
async def test_create_device_duplicate_ip(auth_client: AsyncClient):
    await auth_client.post("/devices", json={
        "ip_address": "192.168.1.2",
        "description": "First Device",
        "poll_interval": 30,
    })

    response = await auth_client.post("/devices", json={
        "ip_address": "192.168.1.2",
        "description": "Second Device",
        "poll_interval": 30,
    })

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_devices(auth_client: AsyncClient):
    for i in range(3):
        await auth_client.post("/devices", json={
            "ip_address": f"10.0.0.{i}",
            "description": f"Device {i}",
            "poll_interval": 30,
        })

    response = await auth_client.get("/devices")

    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3


@pytest.mark.asyncio
async def test_create_device_batch(auth_client: AsyncClient):
    response = await auth_client.post("/devices/batch", json={
        "devices": [
            {"ip_address": "10.1.1.1", "description": "Batch 1", "poll_interval": 30},
            {"ip_address": "10.1.1.2", "description": "Batch 2", "poll_interval": 30},
            {"ip_address": "10.1.1.3", "description": "Batch 3", "poll_interval": 30},
        ]
    })

    assert response.status_code == 201
    data = response.json()
    assert len(data) == 3