from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Optional

from app.core.config import Settings, settings
from app.core.time_utils import now_local
from app.services.alert_service import AlertService
from app.services.device_service import DeviceService
from app.services.state_service import StateService
from app.services.usage_service import UsageService
from app.services.websocket_manager import WebSocketManager


class SimulatorService:
    def __init__(
        self,
        devices: DeviceService,
        usage: UsageService,
        alerts: AlertService,
        state: StateService,
        websocket_manager: WebSocketManager,
        cfg: Settings = settings,
    ):
        self.devices = devices
        self.usage = usage
        self.alerts = alerts
        self.state = state
        self.websocket_manager = websocket_manager
        self.settings = cfg
        self._step = 0
        self._last_tick = now_local()
        self._task: Optional[asyncio.Task] = None

    def start(self) -> asyncio.Task:
        self._task = asyncio.create_task(self.run(), name='office-device-simulator')
        return self._task

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def run(self) -> None:
        while True:
            await asyncio.sleep(max(1, self.settings.simulator_tick_seconds))
            await self.tick()

    async def tick(self, *, force_after_hours: bool = False) -> None:
        before = now_local()
        previous_total = self.usage.calculate_total_watts(self.devices.list_devices())
        elapsed = max(0.0, (before - self._last_tick).total_seconds())
        self.usage.accumulate_energy(previous_total, elapsed, at=before)

        if self.settings.simulator_mode == 'demo':
            self._demo_step()
        else:
            self.devices.random_update(max_changes=2, change_probability=0.55)

        self.alerts.evaluate(self.devices.list_devices(), force_after_hours=force_after_hours)
        self._last_tick = before
        await self.websocket_manager.broadcast(self.state.build_live_state())

    def _demo_step(self) -> None:
        now = now_local()
        step = self._step % 6
        if step == 0:
            self.devices.set_status('drawing_light_1', 'on')
            self.devices.set_status('drawing_fan_1', 'on')
        elif step == 1:
            self.devices.set_status('drawing_light_2', 'on')
            self.devices.set_status('work1_light_1', 'on')
        elif step == 2:
            self.devices.set_status('work1_fan_1', 'on')
            self.devices.set_status('work1_light_2', 'on')
        elif step == 3:
            long_ago = now - timedelta(hours=2, minutes=10)
            self.devices.set_room_devices('work2', 'on', changed_at=long_ago, on_since=long_ago)
        elif step == 4:
            self.devices.set_status('drawing_light_1', 'off')
            self.devices.set_status('drawing_light_2', 'off')
            self.devices.set_status('drawing_fan_1', 'off')
        elif step == 5:
            self.devices.set_room_devices('work1', 'off')
        self._step += 1
