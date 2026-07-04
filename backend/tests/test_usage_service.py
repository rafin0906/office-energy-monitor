from datetime import timedelta

from app.core.time_utils import now_local
from app.services.device_service import DeviceService
from app.services.usage_service import UsageService


def test_total_watts_calculation():
    devices = DeviceService()
    usage = UsageService()
    devices.set_status('drawing_fan_1', 'on')
    devices.set_status('drawing_light_1', 'on')
    assert usage.calculate_total_watts(devices.list_devices()) == 75


def test_kwh_accumulation():
    usage = UsageService()
    usage.accumulate_energy(1000, 3600, at=now_local() + timedelta(seconds=1))
    summary = usage.get_summary([])
    assert summary.today_estimated_kwh == 1.0
