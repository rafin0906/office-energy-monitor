from fastapi.testclient import TestClient

from app.main import app


def test_health_and_devices_api():
    with TestClient(app) as client:
        health = client.get('/health')
        assert health.status_code == 200
        assert health.json()['ok'] is True
        assert health.json()['device_count'] == 15

        devices = client.get('/api/devices')
        assert devices.status_code == 200
        assert devices.json()['count'] == 15


def test_room_and_usage_api():
    with TestClient(app) as client:
        room = client.get('/api/rooms/work1')
        assert room.status_code == 200
        assert room.json()['room_id'] == 'work1'

        usage = client.get('/api/usage')
        assert usage.status_code == 200
        assert 'total_current_watts' in usage.json()


def test_invalid_room_returns_404():
    with TestClient(app) as client:
        res = client.get('/api/rooms/unknown-room')
        assert res.status_code == 404
