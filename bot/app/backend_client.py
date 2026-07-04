from __future__ import annotations

import httpx


class BackendClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self._client = httpx.AsyncClient(timeout=10.0)

    async def close(self) -> None:
        await self._client.aclose()

    async def _get(self, path: str):
        response = await self._client.get(f'{self.base_url}{path}')
        response.raise_for_status()
        return response.json()

    async def _post(self, path: str):
        response = await self._client.post(f'{self.base_url}{path}')
        response.raise_for_status()
        return response.json()

    async def get_state(self):
        return await self._get('/api/state')

    async def get_rooms(self):
        return await self._get('/api/rooms')

    async def get_room(self, room_id: str):
        return await self._get(f'/api/rooms/{room_id}')

    async def get_usage(self):
        return await self._get('/api/usage')

    async def get_alerts(self, *, unnotified: bool = False):
        suffix = '?unnotified=true' if unnotified else ''
        return await self._get(f'/api/alerts{suffix}')

    async def mark_alert_notified(self, alert_id: str):
        return await self._post(f'/api/alerts/{alert_id}/mark-notified')
