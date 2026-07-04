from app.services.device_service import DeviceService


def test_generated_device_count_and_watts():
    service = DeviceService()
    devices = service.list_devices()
    assert len(devices) == 15
    assert sum(1 for d in devices if d.type == 'fan') == 6
    assert sum(1 for d in devices if d.type == 'light') == 9
    assert all(d.rated_watts == 60 for d in devices if d.type == 'fan')
    assert all(d.rated_watts == 15 for d in devices if d.type == 'light')


def test_toggle_updates_watts_and_on_since():
    service = DeviceService()
    device = service.toggle_device('drawing_fan_1')
    assert device.status == 'on'
    assert device.current_watts == 60
    assert device.on_since is not None

    device = service.toggle_device('drawing_fan_1')
    assert device.status == 'off'
    assert device.current_watts == 0
    assert device.on_since is None


def test_room_summary():
    service = DeviceService()
    service.set_status('work1_fan_1', 'on')
    service.set_status('work1_light_1', 'on')
    detail = service.get_room_detail('work1')
    assert detail.fans_on == 1
    assert detail.lights_on == 1
    assert detail.current_watts == 75
