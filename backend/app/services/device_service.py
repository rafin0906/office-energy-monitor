from __future__ import annotations

import random
from datetime import datetime
from threading import RLock
from typing import Dict, Iterable, List, Optional

from app.core.config import RoomConfig, Settings, settings
from app.core.time_utils import now_local
from app.models.schemas import Device, DeviceStatus, RoomDetail, RoomSummary


class DeviceNotFoundError(KeyError):
    pass


class RoomNotFoundError(KeyError):
    pass


class DeviceService:
    """In-memory source of truth for current simulated devices."""

    def __init__(self, cfg: Settings = settings):
        self.settings = cfg
        self._lock = RLock()
        self.rooms: Dict[str, RoomConfig] = {room.id: room for room in cfg.rooms}
        self._devices: Dict[str, Device] = {}
        self.initialize_devices()

    def initialize_devices(self) -> None:
        with self._lock:
            self._devices = {}
            created = now_local()
            template = self.settings.device_template
            for room in self.settings.rooms:
                for idx in range(1, template.fans_per_room + 1):
                    device_id = f'{room.id}_fan_{idx}'
                    self._devices[device_id] = Device(
                        id=device_id,
                        name=f'Fan {idx}',
                        type='fan',
                        room_id=room.id,
                        room_name=room.name,
                        status='off',
                        rated_watts=template.fan_watts,
                        current_watts=0,
                        last_changed=created,
                        on_since=None,
                    )
                for idx in range(1, template.lights_per_room + 1):
                    device_id = f'{room.id}_light_{idx}'
                    self._devices[device_id] = Device(
                        id=device_id,
                        name=f'Light {idx}',
                        type='light',
                        room_id=room.id,
                        room_name=room.name,
                        status='off',
                        rated_watts=template.light_watts,
                        current_watts=0,
                        last_changed=created,
                        on_since=None,
                    )

    def list_devices(self) -> List[Device]:
        with self._lock:
            return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: str) -> Device:
        with self._lock:
            if device_id not in self._devices:
                raise DeviceNotFoundError(device_id)
            return self._devices[device_id].model_copy(deep=True)

    def get_devices_by_room(self, room_id: str) -> List[Device]:
        self._validate_room(room_id)
        with self._lock:
            return [
                device.model_copy(deep=True)
                for device in self._devices.values()
                if device.room_id == room_id
            ]

    def set_status(
        self,
        device_id: str,
        status: DeviceStatus,
        *,
        changed_at: Optional[datetime] = None,
        on_since: Optional[datetime] = None,
    ) -> Device:
        with self._lock:
            if device_id not in self._devices:
                raise DeviceNotFoundError(device_id)
            device = self._devices[device_id]
            changed_at = changed_at or now_local()
            if device.status != status:
                device.status = status
                device.last_changed = changed_at
                if status == 'on':
                    device.on_since = on_since or changed_at
                else:
                    device.on_since = None
            elif status == 'on' and on_since is not None:
                device.on_since = on_since
            device.current_watts = device.rated_watts if device.status == 'on' else 0
            self._devices[device_id] = device
            return device.model_copy(deep=True)

    def toggle_device(self, device_id: str) -> Device:
        current = self.get_device(device_id)
        new_status: DeviceStatus = 'off' if current.status == 'on' else 'on'
        return self.set_status(device_id, new_status)

    def set_room_devices(
        self,
        room_id: str,
        status: DeviceStatus,
        *,
        changed_at: Optional[datetime] = None,
        on_since: Optional[datetime] = None,
    ) -> List[Device]:
        self._validate_room(room_id)
        updated = []
        for device in self.get_devices_by_room(room_id):
            updated.append(
                self.set_status(
                    device.id,
                    status,
                    changed_at=changed_at,
                    on_since=on_since,
                )
            )
        return updated

    def random_update(self, max_changes: int = 2, change_probability: float = 0.55) -> List[Device]:
        if random.random() > change_probability:
            return []
        devices = self.list_devices()
        random.shuffle(devices)
        change_count = random.randint(1, max(1, max_changes))
        changed = []
        for device in devices[:change_count]:
            changed.append(self.toggle_device(device.id))
        return changed

    def get_room_summaries(self) -> List[RoomSummary]:
        summaries = []
        for room in self.settings.rooms:
            devices = self.get_devices_by_room(room.id)
            summaries.append(self._build_room_summary(room, devices))
        return summaries

    def get_room_detail(self, room_id: str) -> RoomDetail:
        room = self._validate_room(room_id)
        devices = self.get_devices_by_room(room_id)
        summary = self._build_room_summary(room, devices)
        return RoomDetail(**summary.model_dump(), devices=devices)

    def _build_room_summary(self, room: RoomConfig, devices: Iterable[Device]) -> RoomSummary:
        device_list = list(devices)
        fans_on = sum(1 for device in device_list if device.type == 'fan' and device.status == 'on')
        lights_on = sum(1 for device in device_list if device.type == 'light' and device.status == 'on')
        devices_on = fans_on + lights_on
        current_watts = sum(device.current_watts for device in device_list)
        if devices_on == 0:
            status_text = 'all off'
        else:
            fan_text = f'{fans_on} fan{"s" if fans_on != 1 else ""} ON'
            light_text = f'{lights_on} light{"s" if lights_on != 1 else ""} ON'
            status_text = f'{fan_text}, {light_text}'
        return RoomSummary(
            room_id=room.id,
            room_name=room.name,
            purpose=room.purpose,
            total_devices=len(device_list),
            fans_on=fans_on,
            lights_on=lights_on,
            devices_on=devices_on,
            current_watts=current_watts,
            status_text=status_text,
        )

    def _validate_room(self, room_id: str) -> RoomConfig:
        if room_id not in self.rooms:
            raise RoomNotFoundError(room_id)
        return self.rooms[room_id]
