from __future__ import annotations

from app.core.time_utils import now_local
from app.models.schemas import LiveState
from app.services.alert_service import AlertService
from app.services.device_service import DeviceService
from app.services.usage_service import UsageService


class StateService:
    def __init__(self, devices: DeviceService, usage: UsageService, alerts: AlertService):
        self.devices = devices
        self.usage = usage
        self.alerts = alerts

    def build_live_state(self) -> LiveState:
        device_list = self.devices.list_devices()
        return LiveState(
            timestamp=now_local(),
            devices=device_list,
            rooms=self.devices.get_room_summaries(),
            usage=self.usage.get_summary(device_list),
            alerts=self.alerts.list_active(),
            device_count=len(device_list),
        )
