from __future__ import annotations

import json
from typing import Any, Dict

import httpx

from app.agent.prompts import SYSTEM_PROMPT
from app.config import BotSettings


class OfficeEnergyAgent:
    """Friendly response generator. It never owns truth; backend JSON does."""

    def __init__(self, settings: BotSettings):
        self.settings = settings

    async def respond(self, intent: str, data: Dict[str, Any]) -> str:
        fallback = self._deterministic_response(intent, data)
        if not self.settings.llm_enabled or not self.settings.groq_api_key:
            return fallback
        try:
            llm_text = await self._ask_groq(intent, data)
            return llm_text or fallback
        except Exception:
            return fallback

    async def _ask_groq(self, intent: str, data: Dict[str, Any]) -> str:
        payload = {
            'model': self.settings.groq_model,
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': f'Intent: {intent}\nBackend JSON:\n{json.dumps(data, ensure_ascii=False)}'},
            ],
            'temperature': 0.3,
            'max_tokens': 220,
        }
        headers = {'Authorization': f'Bearer {self.settings.groq_api_key}', 'Content-Type': 'application/json'}
        async with httpx.AsyncClient(timeout=12.0) as client:
            response = await client.post('https://api.groq.com/openai/v1/chat/completions', headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
            return body['choices'][0]['message']['content'].strip()

    def _deterministic_response(self, intent: str, data: Dict[str, Any]) -> str:
        if intent == 'status':
            rooms = data.get('rooms', [])
            if not rooms:
                return 'I could not get the office status from the backend right now.'
            lines = ['Here is the office right now:']
            for room in rooms:
                lines.append(f"• {room['room_name']}: {room['status_text']}, using {room['current_watts']}W.")
            return '\n'.join(lines)

        if intent == 'room':
            room = data
            devices = room.get('devices', [])
            lines = [f"{room.get('room_name', 'That room')} is using {room.get('current_watts', 0)}W right now."]
            lines.append(f"Status: {room.get('status_text', 'unknown')}.")
            on_devices = [d for d in devices if d.get('status') == 'on']
            if on_devices:
                lines.append('ON devices: ' + ', '.join(f"{d['name']} ({d['current_watts']}W)" for d in on_devices))
            else:
                lines.append('Everything is OFF in this room.')
            return '\n'.join(lines)

        if intent == 'usage':
            rooms = data.get('rooms', [])
            lines = [
                f"Total power right now: {data.get('total_current_watts', 0)}W.",
                f"Today's estimated usage: {data.get('today_estimated_kwh', 0)} kWh.",
            ]
            if rooms:
                lines.append('Room breakdown: ' + '; '.join(f"{r['room_name']} {r['current_watts']}W" for r in rooms))
            return '\n'.join(lines)

        if intent == 'alerts':
            alerts = data.get('alerts', [])
            if not alerts:
                return 'Good news: there are no active energy alerts right now.'
            return '\n'.join(['Active alerts:'] + [f"⚠️ {a['message']}" for a in alerts])

        return 'I got the data, but I am not sure how to summarize this command yet.'
