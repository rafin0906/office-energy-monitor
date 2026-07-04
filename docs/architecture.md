# Architecture

## Core requirement

The dashboard and Discord bot must reflect the same live data. This project uses the backend as the only source of truth.

```text
Simulated devices → DeviceService → FastAPI REST/WebSocket → Dashboard
                                               └──────────→ Discord bot
```

No Mermaid diagrams are used. The repository includes an SVG system diagram at `docs/system-diagram.svg`.

## Components

### 1. Simulated Device Layer

The simulator updates device states every few seconds. Each device has:

- `status`: `on` or `off`
- `rated_watts`: 60W fan, 15W light
- `current_watts`: rated watts when ON, otherwise 0
- `room_id` and `room_name`
- `last_changed`
- `on_since`

### 2. Backend API

FastAPI exposes REST endpoints and a WebSocket stream. It owns:

- `DeviceService`
- `UsageService`
- `AlertService`
- `SimulatorService`
- `WebSocketManager`

### 3. Dashboard

The dashboard fetches initial state from `/api/state` and then subscribes to `/ws/live`. It shows:

- live device status
- total current power
- per-room power
- active alerts
- office map visualization

### 4. Discord Bot

The bot calls REST API endpoints. Commands do not use hardcoded data.

- `!status` → `/api/rooms`
- `!room work2` → `/api/rooms/work2`
- `!usage` → `/api/usage`
- `!alerts` → `/api/alerts`

### 5. AI Agent Layer

The AI layer is optional. It only rewrites real backend JSON into friendly wording. If the LLM fails, deterministic responses still work.

## Trade-offs

| Decision | Why |
|---|---|
| In-memory state | Fast hackathon demo, simple, reliable |
| Config-driven devices | Handles 15 vs 18 ambiguity safely |
| WebSocket full-state payloads | Simpler frontend, fewer sync bugs |
| Optional LLM | Demo stays reliable without API quota |
| Manual demo endpoints | Easier video recording |

## Validation

- Backend tests verify service logic.
- API tests verify core endpoints.
- Dashboard can be validated by watching live updates.
- Discord bot values can be compared with dashboard values.
