from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv

load_dotenv()
load_dotenv('../.env')
load_dotenv('../../.env')


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'y', 'on'}


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class RoomConfig:
    id: str
    name: str
    purpose: str


@dataclass(frozen=True)
class DeviceTemplate:
    fans_per_room: int = 2
    lights_per_room: int = 3
    fan_watts: int = 60
    light_watts: int = 15


@dataclass(frozen=True)
class Settings:
    backend_host: str = os.getenv('BACKEND_HOST', '0.0.0.0')
    backend_port: int = _int_env('BACKEND_PORT', 8000)
    simulator_tick_seconds: int = _int_env('SIMULATOR_TICK_SECONDS', 7)
    simulator_mode: str = os.getenv('SIMULATOR_MODE', 'demo').strip().lower()
    simulator_enabled: bool = _bool_env('SIMULATOR_ENABLED', True)
    office_timezone: str = os.getenv('OFFICE_TIMEZONE', 'Asia/Dhaka')
    office_hours_start: str = os.getenv('OFFICE_HOURS_START', '09:00')
    office_hours_end: str = os.getenv('OFFICE_HOURS_END', '17:00')
    cors_origins: List[str] = field(default_factory=lambda: [
        origin.strip()
        for origin in os.getenv(
            'CORS_ORIGINS',
            'http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000',
        ).split(',')
        if origin.strip()
    ])
    rooms: List[RoomConfig] = field(default_factory=lambda: [
        RoomConfig(id='drawing', name='Drawing Room', purpose='Waiting area'),
        RoomConfig(id='work1', name='Work Room 1', purpose='Employee workspace'),
        RoomConfig(id='work2', name='Work Room 2', purpose='Employee workspace'),
    ])
    device_template: DeviceTemplate = field(default_factory=DeviceTemplate)


settings = Settings()
