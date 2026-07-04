from __future__ import annotations

from datetime import date, datetime
from threading import RLock
from typing import Iterable, List

from app.core.time_utils import now_local
from app.models.schemas import Device, RoomUsage, UsageSummary


class UsageService:
    """Calculates current power and accumulates estimated daily energy."""

    def __init__(self):
        self._lock = RLock()
        now = now_local()
        self._current_date: date = now.date()
        self._today_kwh: float = 0.0
        self._last_updated: datetime = now

    def reset(self) -> None:
        with self._lock:
            now = now_local()
            self._current_date = now.date()
            self._today_kwh = 0.0
            self._last_updated = now

    def calculate_total_watts(self, devices: Iterable[Device]) -> int:
        return sum(device.current_watts for device in devices)

    def calculate_room_usages(self, devices: Iterable[Device]) -> List[RoomUsage]:
        room_map = {}
        for device in devices:
            if device.room_id not in room_map:
                room_map[device.room_id] = {
                    'room_id': device.room_id,
                    'room_name': device.room_name,
                    'current_watts': 0,
                }
            room_map[device.room_id]['current_watts'] += device.current_watts
        return [RoomUsage(**payload) for payload in room_map.values()]

    def accumulate_energy(self, previous_total_watts: int, elapsed_seconds: float, *, at: datetime | None = None) -> None:
        if elapsed_seconds <= 0:
            return
        with self._lock:
            at = at or now_local()
            if at.date() != self._current_date:
                self._current_date = at.date()
                self._today_kwh = 0.0
            elapsed_hours = elapsed_seconds / 3600.0
            self._today_kwh += (previous_total_watts * elapsed_hours) / 1000.0
            self._last_updated = at

    def get_summary(self, devices: Iterable[Device]) -> UsageSummary:
        device_list = list(devices)
        with self._lock:
            return UsageSummary(
                total_current_watts=self.calculate_total_watts(device_list),
                today_estimated_kwh=round(self._today_kwh, 4),
                rooms=self.calculate_room_usages(device_list),
                updated_at=self._last_updated,
            )
