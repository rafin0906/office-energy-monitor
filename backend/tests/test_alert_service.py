from datetime import timedelta

from app.core.time_utils import now_local
from app.services.alert_service import AlertService
from app.services.device_service import DeviceService


def test_after_hours_alert_for_on_device():
    devices = DeviceService()
    alerts = AlertService()
    devices.set_status('work2_fan_1', 'on')
    active = alerts.evaluate(devices.list_devices(), force_after_hours=True)
    assert any(alert.type == 'after_hours' and alert.room_id == 'work2' for alert in active)


def test_all_room_devices_on_for_two_hours_alert():
    devices = DeviceService()
    alerts = AlertService()
    long_ago = now_local() - timedelta(hours=2, minutes=5)
    devices.set_room_devices('work2', 'on', changed_at=long_ago, on_since=long_ago)
    active = alerts.evaluate(devices.list_devices(), at=now_local())
    assert any(alert.type == 'room_all_on_2h' and alert.room_id == 'work2' for alert in active)


def test_duplicate_alert_is_not_created():
    devices = DeviceService()
    alerts = AlertService()
    devices.set_status('drawing_light_1', 'on')
    first = alerts.evaluate(devices.list_devices(), force_after_hours=True)
    second = alerts.evaluate(devices.list_devices(), force_after_hours=True)
    assert len(first) == len(second)
