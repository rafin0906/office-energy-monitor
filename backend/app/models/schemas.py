from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

DeviceType = Literal['fan', 'light']
DeviceStatus = Literal['on', 'off']
AlertSeverity = Literal['info', 'warning', 'critical']


class Room(BaseModel):
    id: str
    name: str
    purpose: str


class Device(BaseModel):
    id: str
    name: str
    type: DeviceType
    room_id: str
    room_name: str
    status: DeviceStatus = 'off'
    rated_watts: int
    current_watts: int = 0
    last_changed: datetime
    on_since: Optional[datetime] = None


class RoomSummary(BaseModel):
    room_id: str
    room_name: str
    purpose: str
    total_devices: int
    fans_on: int
    lights_on: int
    devices_on: int
    current_watts: int
    status_text: str


class RoomDetail(RoomSummary):
    devices: List[Device]


class RoomUsage(BaseModel):
    room_id: str
    room_name: str
    current_watts: int


class UsageSummary(BaseModel):
    total_current_watts: int
    today_estimated_kwh: float
    rooms: List[RoomUsage]
    updated_at: datetime


class Alert(BaseModel):
    id: str
    key: str
    type: str
    severity: AlertSeverity = 'warning'
    room_id: str
    room_name: str
    message: str
    created_at: datetime
    active: bool = True
    resolved_at: Optional[datetime] = None
    discord_notified: bool = False


class LiveState(BaseModel):
    type: str = 'state_update'
    timestamp: datetime
    devices: List[Device]
    rooms: List[RoomSummary]
    usage: UsageSummary
    alerts: List[Alert]
    device_count: int = Field(description='Calculated from config, not hardcoded')


class ToggleResponse(BaseModel):
    ok: bool
    device: Device
    state: LiveState
