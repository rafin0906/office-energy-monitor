from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings
from app.services.alert_service import AlertService
from app.services.device_service import DeviceService
from app.services.simulator_service import SimulatorService
from app.services.state_service import StateService
from app.services.usage_service import UsageService
from app.services.websocket_manager import WebSocketManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.devices = DeviceService(settings)
    app.state.usage = UsageService()
    app.state.alerts = AlertService(settings)
    app.state.ws = WebSocketManager()
    app.state.state = StateService(app.state.devices, app.state.usage, app.state.alerts)
    app.state.simulator = SimulatorService(
        app.state.devices,
        app.state.usage,
        app.state.alerts,
        app.state.state,
        app.state.ws,
        settings,
    )
    app.state.alerts.evaluate(app.state.devices.list_devices())

    if settings.simulator_enabled:
        app.state.simulator.start()
    try:
        yield
    finally:
        await app.state.simulator.stop()


app = FastAPI(
    title='Office Energy Monitor API',
    description='Single source of truth for simulated office lights/fans, dashboard, and Discord bot.',
    version='1.0.0',
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins + ['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(router)
