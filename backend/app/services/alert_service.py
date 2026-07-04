from __future__ import annotations

from datetime import datetime, timedelta
from threading import RLock
from typing import Dict, Iterable, List, Set

from app.core.config import Settings, settings
from app.core.time_utils import now_local, parse_hhmm
from app.models.schemas import Alert, Device


class AlertNotFoundError(KeyError):
    pass


class AlertService:
    def __init__(self, cfg: Settings = settings):
        self.settings = cfg
        self._lock = RLock()
        self._alerts: Dict[str, Alert] = {}

    def list_active(self, *, unnotified: bool = False) -> List[Alert]:
        with self._lock:
            alerts = [alert for alert in self._alerts.values() if alert.active]
            if unnotified:
                alerts = [alert for alert in alerts if not alert.discord_notified]
            return [alert.model_copy(deep=True) for alert in sorted(alerts, key=lambda a: a.created_at, reverse=True)]

    def mark_notified(self, alert_id: str) -> Alert:
        with self._lock:
            if alert_id not in self._alerts:
                raise AlertNotFoundError(alert_id)
            alert = self._alerts[alert_id]
            alert.discord_notified = True
            self._alerts[alert_id] = alert
            return alert.model_copy(deep=True)

    def evaluate(self, devices: Iterable[Device], *, at: datetime | None = None, force_after_hours: bool = False) -> List[Alert]:
        at = at or now_local()
        device_list = list(devices)
        active_keys: Set[str] = set()
        devices_by_room: Dict[str, List[Device]] = {}
        for device in device_list:
            devices_by_room.setdefault(device.room_id, []).append(device)

        for room_id, room_devices in devices_by_room.items():
            if force_after_hours or self._is_after_hours(at):
                on_devices = [device for device in room_devices if device.status == 'on']
                if on_devices:
                    fans_on = sum(1 for device in on_devices if device.type == 'fan')
                    lights_on = sum(1 for device in on_devices if device.type == 'light')
                    room_name = room_devices[0].room_name
                    message = f'{room_name} has {fans_on} fan{"s" if fans_on != 1 else ""} and {lights_on} light{"s" if lights_on != 1 else ""} ON after office hours.'
                    key = f'after_hours:{room_id}'
                    active_keys.add(key)
                    self._upsert_alert(
                        key=key,
                        alert_type='after_hours',
                        severity='warning',
                        room_id=room_id,
                        room_name=room_name,
                        message=message,
                        at=at,
                    )

            if room_devices and all(device.status == 'on' and device.on_since for device in room_devices):
                earliest_on = min(device.on_since for device in room_devices if device.on_since is not None)
                if at - earliest_on >= timedelta(hours=2):
                    room_name = room_devices[0].room_name
                    key = f'room_all_on_2h:{room_id}'
                    active_keys.add(key)
                    self._upsert_alert(
                        key=key,
                        alert_type='room_all_on_2h',
                        severity='critical',
                        room_id=room_id,
                        room_name=room_name,
                        message=f'All devices in {room_name} have been ON for more than 2 hours.',
                        at=at,
                    )

        self._resolve_missing(active_keys, at)
        return self.list_active()

    def _upsert_alert(self, *, key: str, alert_type: str, severity: str, room_id: str, room_name: str, message: str, at: datetime) -> None:
        with self._lock:
            alert_id = key.replace(':', '_')
            existing = self._alerts.get(alert_id)
            if existing and existing.active:
                existing.message = message
                existing.severity = severity  # type: ignore[assignment]
                self._alerts[alert_id] = existing
                return
            self._alerts[alert_id] = Alert(
                id=alert_id,
                key=key,
                type=alert_type,
                severity=severity,  # type: ignore[arg-type]
                room_id=room_id,
                room_name=room_name,
                message=message,
                created_at=at,
                active=True,
                resolved_at=None,
                discord_notified=False,
            )

    def _resolve_missing(self, active_keys: Set[str], at: datetime) -> None:
        with self._lock:
            for alert in self._alerts.values():
                if alert.active and alert.key not in active_keys:
                    alert.active = False
                    alert.resolved_at = at

    def _is_after_hours(self, at: datetime) -> bool:
        start = parse_hhmm(self.settings.office_hours_start)
        end = parse_hhmm(self.settings.office_hours_end)
        current = at.timetz()
        return current < start or current >= end
