# Office Energy Monitor + Discord AI Agent

A hackathon-ready office electricity monitoring system. It simulates lights and fans across three rooms, exposes one shared backend source of truth, streams live updates to a web dashboard, and lets a Discord bot answer questions using the same live data.

## Features

- **Single backend source of truth** for room/device state.
- **Dynamic simulated devices** that change over time.
- **FastAPI REST API** for devices, rooms, usage, alerts, and demo controls.
- **WebSocket live stream** for dashboard updates without page refresh.
- **React/Vite dashboard** with room cards, power summary, active alerts, and an office map.
- **Discord bot** with `!status`, `!room <name>`, `!usage`, `!alerts`, and `!help`.
- **Optional AI response layer** for friendly Discord replies, with deterministic fallback.
- **Alert engine** for after-hours usage and rooms where every device has been on for over two hours.
- **Docs and diagrams** for architecture, hardware pin mapping, and demo flow.

## Problem-statement device-count note

The PDF describes 3 rooms, each with 2 fans and 3 lights. That equals:

- Fans: `3 × 2 = 6`
- Lights: `3 × 3 = 9`
- Total: `15 devices`

The statement also mentions 18 devices in some sections. This implementation follows the fixed room layout and keeps device generation config-driven so totals are calculated instead of hardcoded.

## Repository structure

```text
office-energy-monitor/
├── backend/                 # FastAPI + WebSocket + simulator
├── dashboard/               # React + Vite dashboard
├── bot/                     # discord.py bot + optional AI agent
├── docs/                    # architecture, hardware, diagrams, demo script
├── scripts/                 # helper scripts
├── .env.example
├── Makefile
└── README.md
```

## Architecture

```text
Simulated Device Layer
        ↓
FastAPI Backend API + State Services
        ↓                         ↓
React Dashboard via WebSocket      Discord Bot via REST API
```

The dashboard and bot do not store separate reality. They both read from the backend.

See [`docs/architecture.md`](docs/architecture.md) and [`docs/system-diagram.svg`](docs/system-diagram.svg).

## Quick start

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000/docs
```

### 2. Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Open the Vite URL, usually:

```text
http://localhost:5173
```

### 3. Discord bot

Create `.env` from `.env.example`, add your token and channel ID, then:

```bash
cd bot
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

Required Discord developer setting: enable **Message Content Intent** for the bot.

## Environment variables

Copy `.env.example` to `.env` in the project root, or export the variables in your shell.

```env
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
SIMULATOR_TICK_SECONDS=7
SIMULATOR_MODE=demo
SIMULATOR_ENABLED=true
OFFICE_TIMEZONE=Asia/Dhaka

VITE_BACKEND_HTTP_URL=http://localhost:8000
VITE_BACKEND_WS_URL=ws://localhost:8000

DISCORD_BOT_TOKEN=your_discord_bot_token_here
DISCORD_ALERT_CHANNEL_ID=your_channel_id_here
BACKEND_BASE_URL=http://localhost:8000

LLM_ENABLED=false
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

## Backend API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/state` | Full current state |
| GET | `/api/devices` | All devices |
| GET | `/api/rooms` | Room summaries |
| GET | `/api/rooms/{room_id}` | One room detail |
| GET | `/api/usage` | Total/per-room power and kWh |
| GET | `/api/alerts` | Active alerts |
| GET | `/api/alerts?unnotified=true` | Alerts not yet sent to Discord |
| POST | `/api/alerts/{alert_id}/mark-notified` | Mark alert as sent to Discord |
| POST | `/api/devices/{device_id}/toggle` | Toggle a device manually |
| POST | `/api/devices/{device_id}/status?status=on` | Force device status |
| POST | `/api/simulator/tick` | Trigger one simulator tick |
| POST | `/api/demo/after-hours` | Force after-hours demo state |
| POST | `/api/demo/all-on-long` | Force 2-hour all-on alert state |
| WS | `/ws/live` | Live dashboard stream |

## Discord commands

| Command | Example | What it does |
|---|---|---|
| `!status` | `!status` | Office-wide room summary |
| `!room <name>` | `!room work2` | Specific room status |
| `!usage` | `!usage` | Current watts and estimated daily kWh |
| `!alerts` | `!alerts` | Active alerts |
| `!help` | `!help` | Command list |

The bot responses are generated from backend data. The optional LLM only rewrites the real JSON into a friendly message.

## Demo mode

Set:

```env
SIMULATOR_MODE=demo
SIMULATOR_ENABLED=true
```

Demo mode cycles through predictable changes so your video recording is smooth:

1. Drawing Room starts consuming power.
2. Work Room 1 starts consuming power.
3. Work Room 2 turns all devices on.
4. A long-running all-on alert is triggered.
5. Some rooms reset while Work Room 2 stays suspicious.

You can also manually trigger demo states:

```bash
curl -X POST http://localhost:8000/api/demo/after-hours
curl -X POST http://localhost:8000/api/demo/all-on-long
```

## Testing

Backend tests:

```bash
cd backend
pytest -q
```

The test suite covers device generation, watt calculations, kWh accumulation, alert rules, and API basics.

## Hardware schematic

See:

- [`docs/hardware-pin-map.md`](docs/hardware-pin-map.md)
- [`docs/hardware-schematic.svg`](docs/hardware-schematic.svg)

The schematic is a representative one-room ESP32 design using switches, LEDs, fan indicators, and optional current sensing. It avoids unsafe direct mains wiring.

## Video demo outline

See [`docs/demo-script.md`](docs/demo-script.md).

## Future improvements

- Persist state/usage history into SQLite/Postgres.
- Add authentication for dashboard admin controls.
- Add charts for hourly energy consumption.
- Add device control commands with role permissions.
- Replace simulated data with MQTT from ESP32 hardware.
