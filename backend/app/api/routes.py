from __future__ import annotations

from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Request, WebSocket, WebSocketDisconnect

from app.core.time_utils import now_local
from app.services.alert_service import AlertNotFoundError
from app.services.device_service import DeviceNotFoundError, RoomNotFoundError

router = APIRouter()


def services(request: Request):
    return request.app.state.devices, request.app.state.usage, request.app.state.alerts, request.app.state.state, request.app.state.ws


@router.get('/health')
def health(request: Request):
    state = request.app.state.state.build_live_state()
    return {
        'ok': True,
        'service': 'office-energy-backend',
        'device_count': state.device_count,
        'timestamp': state.timestamp,
    }


@router.get('/api/state')
def get_state(request: Request):
    return request.app.state.state.build_live_state()


@router.get('/api/devices')
def get_devices(request: Request):
    device_service = request.app.state.devices
    devices = device_service.list_devices()
    return {'devices': devices, 'count': len(devices), 'updated_at': now_local()}


@router.get('/api/rooms')
def get_rooms(request: Request):
    rooms = request.app.state.devices.get_room_summaries()
    return {'rooms': rooms, 'count': len(rooms), 'updated_at': now_local()}


@router.get('/api/rooms/{room_id}')
def get_room(room_id: str, request: Request):
    try:
        return request.app.state.devices.get_room_detail(room_id)
    except RoomNotFoundError:
        raise HTTPException(status_code=404, detail=f'Unknown room_id: {room_id}')


@router.get('/api/usage')
def get_usage(request: Request):
    return request.app.state.usage.get_summary(request.app.state.devices.list_devices())


@router.get('/api/alerts')
def get_alerts(request: Request, unnotified: bool = Query(False)):
    return {'alerts': request.app.state.alerts.list_active(unnotified=unnotified), 'updated_at': now_local()}


@router.post('/api/alerts/{alert_id}/mark-notified')
def mark_alert_notified(alert_id: str, request: Request):
    try:
        alert = request.app.state.alerts.mark_notified(alert_id)
        return {'ok': True, 'alert': alert}
    except AlertNotFoundError:
        raise HTTPException(status_code=404, detail=f'Unknown alert_id: {alert_id}')


@router.post('/api/devices/{device_id}/toggle')
async def toggle_device(device_id: str, request: Request):
    try:
        device = request.app.state.devices.toggle_device(device_id)
        request.app.state.alerts.evaluate(request.app.state.devices.list_devices())
        state = request.app.state.state.build_live_state()
        await request.app.state.ws.broadcast(state)
        return {'ok': True, 'device': device, 'state': state}
    except DeviceNotFoundError:
        raise HTTPException(status_code=404, detail=f'Unknown device_id: {device_id}')


@router.post('/api/devices/{device_id}/status')
async def set_device_status(device_id: str, status: Literal['on', 'off'], request: Request):
    try:
        device = request.app.state.devices.set_status(device_id, status)
        request.app.state.alerts.evaluate(request.app.state.devices.list_devices())
        state = request.app.state.state.build_live_state()
        await request.app.state.ws.broadcast(state)
        return {'ok': True, 'device': device, 'state': state}
    except DeviceNotFoundError:
        raise HTTPException(status_code=404, detail=f'Unknown device_id: {device_id}')


@router.post('/api/simulator/tick')
async def simulator_tick(request: Request, force_after_hours: bool = Query(False)):
    await request.app.state.simulator.tick(force_after_hours=force_after_hours)
    return {'ok': True, 'state': request.app.state.state.build_live_state()}


@router.post('/api/demo/after-hours')
async def demo_after_hours(request: Request):
    request.app.state.devices.set_status('work2_fan_1', 'on')
    request.app.state.devices.set_status('work2_fan_2', 'on')
    request.app.state.devices.set_status('work2_light_1', 'on')
    request.app.state.devices.set_status('work2_light_2', 'on')
    request.app.state.devices.set_status('work2_light_3', 'on')
    request.app.state.alerts.evaluate(request.app.state.devices.list_devices(), force_after_hours=True)
    state = request.app.state.state.build_live_state()
    await request.app.state.ws.broadcast(state)
    return {'ok': True, 'state': state}


@router.post('/api/demo/all-on-long')
async def demo_all_on_long(request: Request, room_id: str = Query('work2')):
    long_ago = now_local() - timedelta(hours=2, minutes=10)
    try:
        request.app.state.devices.set_room_devices(room_id, 'on', changed_at=long_ago, on_since=long_ago)
    except RoomNotFoundError:
        raise HTTPException(status_code=404, detail=f'Unknown room_id: {room_id}')
    request.app.state.alerts.evaluate(request.app.state.devices.list_devices())
    state = request.app.state.state.build_live_state()
    await request.app.state.ws.broadcast(state)
    return {'ok': True, 'state': state}


@router.websocket('/ws/live')
async def websocket_live(websocket: WebSocket):
    manager = websocket.app.state.ws
    await manager.connect(websocket)
    try:
        await websocket.send_text(websocket.app.state.state.build_live_state().model_dump_json())
        while True:
            # Keep the connection alive. The dashboard does not need to send messages.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
