import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_terminal(auth_client: AsyncClient):
    device_response = await auth_client.post("/devices", json={
        "ip_address": "192.168.2.1",
        "description": "Parent Device",
        "poll_interval": 30,
    })
    device_uuid = device_response.json()["uuid"]

    response = await auth_client.post("/terminals", json={
        "device_uuid": device_uuid,
        "mac": "00:11:22:33:44:55",
        "model": "Test Terminal",
    })

    assert response.status_code == 201
    data = response.json()
    assert data["mac"] == "00:11:22:33:44:55"
    assert data["device_uuid"] == device_uuid


@pytest.mark.asyncio
async def test_create_terminal_invalid_mac(auth_client: AsyncClient):
    device_response = await auth_client.post("/devices", json={
        "ip_address": "192.168.2.2",
        "description": "Parent Device",
        "poll_interval": 30,
    })
    device_uuid = device_response.json()["uuid"]

    response = await auth_client.post("/terminals", json={
        "device_uuid": device_uuid,
        "mac": "invalid-mac",
        "model": "Test Terminal",
    })

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_terminal_batch(auth_client: AsyncClient):
    device_response = await auth_client.post("/devices", json={
        "ip_address": "192.168.2.3",
        "description": "Parent Device",
        "poll_interval": 30,
    })
    device_uuid = device_response.json()["uuid"]

    response = await auth_client.post("/terminals/batch", json={
        "terminals": [
            {"device_uuid": device_uuid, "mac": "00:11:22:33:44:60", "model": "Terminal 1"},
            {"device_uuid": device_uuid, "mac": "00:11:22:33:44:61", "model": "Terminal 2"},
        ]
    })

    assert response.status_code == 201
    data = response.json()
    assert len(data) == 2
