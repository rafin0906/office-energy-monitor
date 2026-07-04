# Office Energy Monitor + Discord AI Agent  
## Full Step-by-Step Implementation Plan for the Hackathon Problem

> Goal: build a live office electrical-device monitoring system where one simulated device layer feeds one backend, and both the web dashboard and Discord bot read from that same backend.

---

## 0. Executive Summary

You need to build a system for a small office with rooms, lights, and fans. Since there is no real hardware, the project uses simulated device data. The system must show live device states and power usage on a web dashboard, and a Discord bot must answer questions using the same live backend data.

Recommended implementation:

- **Backend:** FastAPI + WebSocket + background simulator
- **State store:** SQLite for persistence, plus in-memory cache for live state
- **Dashboard:** React + Vite + Tailwind CSS
- **Discord bot:** Python `discord.py`
- **AI/LLM layer:** small “OfficeEnergyAgent” that turns real backend data into friendly Discord responses
- **Hardware schematic:** Wokwi or Tinkercad representative circuit for one room using ESP32/Arduino, switches/sensors, fan/light load indicators, and optional current sensing
- **Diagrams:** draw.io / Excalidraw / Figma, not Mermaid

---

## 1. What the Problem Statement Requires

### 1.1 Core story

The boss wants to monitor office lights and fans because people leave them on after leaving. The system must allow monitoring through:

1. A **live web dashboard**
2. A **Discord bot**

Both must reflect the same underlying device state.

### 1.2 Fixed office setup

The statement says the office has:

- Drawing Room
- Work Room 1
- Work Room 2

Each room has:

- 2 fans
- 3 lights

That gives:

- Fans: `3 rooms × 2 = 6`
- Lights: `3 rooms × 3 = 9`
- Total devices: `15`

### 1.3 Important ambiguity

The PDF also mentions “18 devices” in some places, but the room/device breakdown clearly totals **15 devices**, not 18.

**Best engineering decision:**  
Make device count **configuration-driven**. Implement the actual layout as 15 devices, but avoid hardcoding totals everywhere. Add a short note in the README:

> The problem statement mentions 18 devices in a few places, but the fixed layout of 3 rooms × (2 fans + 3 lights) totals 15 devices. The implementation is config-driven and follows the stated room layout.

This protects your project if judges ask about the mismatch.

---

## 2. Final Deliverables Checklist

Your final repository should contain:

```text
office-energy-monitor/
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
├── dashboard/
│   ├── src/
│   ├── package.json
│   └── README.md
├── bot/
│   ├── app/
│   ├── requirements.txt
│   └── README.md
├── docs/
│   ├── system-diagram.png
│   ├── hardware-schematic.png
│   ├── hardware-pin-map.md
│   ├── demo-script.md
│   └── architecture.md
├── .env.example
├── README.md
└── LICENSE
```

Required hackathon deliverables:

| Deliverable | What to submit |
|---|---|
| Public codebase | GitHub/GitLab repo with clean README |
| System diagram | Image file made in draw.io/Excalidraw/Figma |
| Hardware schematic | Wokwi/Tinkercad screenshot/link and explanation |
| Simulated device data | Dynamic state generator in backend |
| Web dashboard | Live status, power, per-room breakdown, alerts |
| Discord bot | Commands reading real backend data |
| Video demo | Under 3 minutes, showing dashboard + bot + architecture |

---

## 3. Recommended Tech Stack

### 3.1 Backend

Use **FastAPI** because it gives:

- REST APIs
- WebSocket support
- background tasks
- easy Python integration with Discord bot and LLMs
- quick hackathon development

Backend dependencies:

```txt
fastapi
uvicorn[standard]
pydantic
python-dotenv
sqlalchemy
aiosqlite
httpx
pytest
pytest-asyncio
```

Optional LLM dependencies:

```txt
langchain
langchain-groq
```

or simply call your LLM provider directly.

### 3.2 Dashboard

Use:

```txt
React
Vite
Tailwind CSS
Recharts
lucide-react
```

Why:

- React is fast for UI components
- Vite is lightweight
- Tailwind makes visual dashboard design quick
- Recharts can show power usage charts
- WebSocket can update UI without refresh

### 3.3 Discord bot

Use:

```txt
discord.py
httpx
python-dotenv
```

Optional for slash commands:

```txt
discord.py app_commands
```

For a hackathon, prefix commands like `!status` are enough and match the statement.

### 3.4 AI agent layer

Build a small agent inside the bot:

```text
Discord message
    ↓
Intent parser
    ↓
Backend tool call
    ↓
Data summarizer
    ↓
Friendly LLM response
    ↓
Discord reply
```

Use deterministic command parsing for required commands. Use LLM only to humanize the response, not to invent data.

---

## 4. System Architecture

### 4.1 One source of truth

The most important architecture requirement is:

```text
Simulated Device Layer → Backend API → Web Dashboard
                                      → Discord Bot
```

The dashboard and bot must not keep separate device state.

### 4.2 Runtime data flow

```text
[Simulator Background Task]
        |
        | updates device states every N seconds
        v
[Backend Device Store]
        |
        | recalculates total watts, room watts, alerts, energy usage
        v
[REST API + WebSocket Server]
        |
        |---------------------> [React Dashboard]
        |
        |---------------------> [Discord Bot]
```

### 4.3 What to put in the high-level system diagram

Do **not** use Mermaid. Use draw.io, Excalidraw, Figma, Canva, or hand-draw it.

Your diagram should contain these boxes:

1. Simulated Office Devices
2. Device Simulator
3. Backend API
4. Device State Store
5. Alert Engine
6. Energy Usage Calculator
7. WebSocket Stream
8. Web Dashboard
9. Discord Bot
10. AI Response Generator
11. User/Boss

Draw arrows like:

```text
Simulated Office Devices
    → Device Simulator
    → Backend API
    → Device State Store
    → WebSocket Stream
    → Dashboard

Backend API
    → Discord Bot
    → AI Response Generator
    → Discord User

Alert Engine
    → Dashboard Alert Panel
    → Discord Proactive Alert Channel
```

### 4.4 Diagram validation checklist

The system diagram is good if someone can answer:

- Where does device state come from?
- Where is the single source of truth?
- How does the dashboard receive live updates?
- How does the bot get the same data?
- Where are alerts generated?
- Where is the AI/LLM used?

---

## 5. Data Model

### 5.1 Device object

Each device should have:

```json
{
  "id": "drawing_fan_1",
  "name": "Fan 1",
  "type": "fan",
  "room_id": "drawing",
  "room_name": "Drawing Room",
  "status": "on",
  "rated_watts": 60,
  "current_watts": 60,
  "last_changed": "2026-07-04T13:30:00+06:00",
  "on_since": "2026-07-04T13:30:00+06:00"
}
```

### 5.2 Room object

```json
{
  "id": "work1",
  "name": "Work Room 1",
  "purpose": "Employees work here"
}
```

### 5.3 Alert object

```json
{
  "id": "alert_20260704_220000_work2_after_hours",
  "type": "after_hours",
  "severity": "warning",
  "room_id": "work2",
  "message": "Work Room 2 has 2 fans and 3 lights ON after office hours.",
  "created_at": "2026-07-04T22:00:00+06:00",
  "active": true
}
```

### 5.4 Usage summary object

```json
{
  "total_current_watts": 270,
  "rooms": {
    "drawing": 75,
    "work1": 120,
    "work2": 75
  },
  "today_estimated_kwh": 4.2
}
```

---

## 6. Room and Device Configuration

Create one central config file.

Example:

```python
ROOMS = [
    {
        "id": "drawing",
        "name": "Drawing Room",
        "purpose": "Waiting area"
    },
    {
        "id": "work1",
        "name": "Work Room 1",
        "purpose": "Employee workspace"
    },
    {
        "id": "work2",
        "name": "Work Room 2",
        "purpose": "Employee workspace"
    }
]

DEVICE_TEMPLATE = {
    "fans_per_room": 2,
    "lights_per_room": 3,
    "fan_watts": 60,
    "light_watts": 15
}
```

Generate devices from config:

```python
def generate_devices():
    devices = []

    for room in ROOMS:
        for i in range(1, 3):
            devices.append({
                "id": f"{room['id']}_fan_{i}",
                "name": f"Fan {i}",
                "type": "fan",
                "room_id": room["id"],
                "room_name": room["name"],
                "rated_watts": 60,
                "status": "off"
            })

        for i in range(1, 4):
            devices.append({
                "id": f"{room['id']}_light_{i}",
                "name": f"Light {i}",
                "type": "light",
                "room_id": room["id"],
                "room_name": room["name"],
                "rated_watts": 15,
                "status": "off"
            })

    return devices
```

---

## 7. Power and Energy Calculation

### 7.1 Current power

Current power is simple:

```python
current_watts = rated_watts if status == "on" else 0
```

Total office power:

```python
total_current_watts = sum(device.current_watts for device in devices)
```

Room power:

```python
room_current_watts = sum(
    device.current_watts
    for device in devices
    if device.room_id == target_room_id
)
```

### 7.2 Energy usage in kWh

Power is instant. Energy is accumulated over time.

Formula:

```text
energy_kWh = watts × hours / 1000
```

For a simulator tick:

```python
elapsed_hours = elapsed_seconds / 3600
energy_kwh += total_current_watts * elapsed_hours / 1000
```

Keep a daily accumulator:

```json
{
  "date": "2026-07-04",
  "kwh": 4.2,
  "last_updated": "2026-07-04T13:35:00+06:00"
}
```

For hackathon simplicity, SQLite or in-memory state is enough.

---

## 8. Backend Implementation Plan

### 8.1 Backend responsibilities

The backend must:

1. Generate initial devices
2. Run background simulation
3. Store device state
4. Calculate current power
5. Calculate today’s estimated kWh
6. Generate alerts
7. Expose REST endpoints
8. Push live updates to dashboard through WebSocket
9. Provide data to Discord bot

### 8.2 Backend folder structure

```text
backend/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   └── time_utils.py
│   ├── models/
│   │   ├── device.py
│   │   ├── room.py
│   │   ├── alert.py
│   │   └── usage.py
│   ├── services/
│   │   ├── device_service.py
│   │   ├── simulator_service.py
│   │   ├── usage_service.py
│   │   ├── alert_service.py
│   │   └── websocket_manager.py
│   ├── api/
│   │   ├── devices.py
│   │   ├── rooms.py
│   │   ├── usage.py
│   │   ├── alerts.py
│   │   └── websocket.py
│   └── db/
│       ├── database.py
│       └── schema.py
├── tests/
└── requirements.txt
```

### 8.3 REST API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend is running |
| GET | `/api/devices` | Return all devices |
| GET | `/api/rooms` | Return all rooms with device summary |
| GET | `/api/rooms/{room_id}` | Return specific room status |
| GET | `/api/usage` | Return total and per-room power usage |
| GET | `/api/alerts` | Return active alerts |
| POST | `/api/simulator/tick` | Manually trigger simulation tick for testing |
| POST | `/api/devices/{device_id}/toggle` | Optional manual demo control |
| WS | `/ws/live` | Push live state to dashboard |

### 8.4 Example `/api/devices` response

```json
{
  "devices": [
    {
      "id": "drawing_fan_1",
      "name": "Fan 1",
      "type": "fan",
      "room_id": "drawing",
      "room_name": "Drawing Room",
      "status": "on",
      "rated_watts": 60,
      "current_watts": 60,
      "last_changed": "2026-07-04T13:30:00+06:00"
    }
  ],
  "count": 15,
  "updated_at": "2026-07-04T13:30:04+06:00"
}
```

### 8.5 Example `/api/usage` response

```json
{
  "total_current_watts": 270,
  "today_estimated_kwh": 4.2,
  "rooms": [
    {
      "room_id": "drawing",
      "room_name": "Drawing Room",
      "current_watts": 75
    },
    {
      "room_id": "work1",
      "room_name": "Work Room 1",
      "current_watts": 120
    },
    {
      "room_id": "work2",
      "room_name": "Work Room 2",
      "current_watts": 75
    }
  ],
  "updated_at": "2026-07-04T13:30:04+06:00"
}
```

### 8.6 WebSocket payload

Whenever device state changes, broadcast:

```json
{
  "type": "state_update",
  "timestamp": "2026-07-04T13:31:10+06:00",
  "devices": [],
  "usage": {},
  "alerts": []
}
```

### 8.7 Backend startup flow

```text
FastAPI startup
    ↓
Load room/device config
    ↓
Initialize device state
    ↓
Start simulator background task
    ↓
Start WebSocket manager
    ↓
API is ready
```

---

## 9. Device Simulator Plan

### 9.1 Simulator behavior

The simulator should make data feel live, but not chaotic.

Recommended behavior:

- Tick every `5–10 seconds`
- Randomly toggle one or more devices sometimes
- Preserve `last_changed`
- Preserve `on_since`
- Recalculate usage after every tick
- Regenerate alerts after every tick
- Broadcast update through WebSocket

### 9.2 Better demo mode

Add a deterministic demo mode:

```env
SIMULATOR_MODE=demo
```

In demo mode, use predictable patterns:

```text
00s: Drawing Room Light 1 ON
10s: Drawing Room Fan 1 ON
20s: Work Room 1 devices ON
30s: Work Room 2 all devices ON
40s: After-hours alert simulation
```

This helps during the video demo because the behavior becomes predictable.

### 9.3 Simulator service pseudocode

```python
async def simulator_loop():
    while True:
        await asyncio.sleep(settings.SIMULATOR_TICK_SECONDS)

        previous_total_watts = usage_service.get_total_watts()
        elapsed_seconds = time_since_last_tick()

        usage_service.accumulate_energy(previous_total_watts, elapsed_seconds)

        changed_devices = device_service.randomly_update_devices()

        alert_service.evaluate_alerts()

        payload = state_service.build_live_payload()

        await websocket_manager.broadcast(payload)
```

---

## 10. Alert Engine Plan

### 10.1 Required alert conditions

The statement gives examples:

1. Devices left on after office hours  
   Office hours: `9 AM – 5 PM`

2. A room where all devices have been on for more than 2 hours continuously

### 10.2 Alert condition 1: after-hours devices ON

Logic:

```python
if current_time < 09:00 or current_time > 17:00:
    for each room:
        if any device is ON:
            create_or_keep_alert(room, "after_hours")
```

Example message:

```text
⚠️ Work Room 2 still has 2 fans and 3 lights ON after office hours.
```

### 10.3 Alert condition 2: all room devices ON for over 2 hours

Logic:

```python
for each room:
    if all devices in room are ON:
        earliest_on_since = min(device.on_since for device in room.devices)
        if now - earliest_on_since >= 2 hours:
            create_or_keep_alert(room, "room_all_on_2h")
```

Example message:

```text
⚠️ All devices in Work Room 2 have been ON for more than 2 hours.
```

### 10.4 Avoid duplicate alerts

Use a stable alert key:

```python
alert_key = f"{alert_type}:{room_id}"
```

If the alert already exists and is active, do not create a duplicate.

### 10.5 Resolve alerts

If the condition is no longer true:

```python
alert.active = False
alert.resolved_at = now
```

### 10.6 Proactive Discord alerts

The bot should post an alert only once per new active alert.

Add field:

```json
{
  "discord_notified": false
}
```

Bot loop:

```python
while True:
    alerts = GET /api/alerts?unnotified=true
    for alert in alerts:
        post to Discord channel
        POST /api/alerts/{id}/mark-notified
```

---

## 11. Dashboard Implementation Plan

### 11.1 Minimum dashboard features

The dashboard must have:

1. Live device status panel
2. Live power consumption meter
3. Per-room power breakdown
4. Active alerts panel
5. Real-time updates without manual refresh

### 11.2 Bonus dashboard feature

A top-view office layout that visually reflects state:

- Light glows when ON
- Fan rotates when ON
- Room color or border changes when active
- Alert room flashes or shows warning badge

### 11.3 Dashboard folder structure

```text
dashboard/
├── src/
│   ├── App.jsx
│   ├── main.jsx
│   ├── api/
│   │   └── client.js
│   ├── hooks/
│   │   └── useLiveOfficeState.js
│   ├── components/
│   │   ├── Header.jsx
│   │   ├── PowerSummary.jsx
│   │   ├── RoomCard.jsx
│   │   ├── DeviceStatusPanel.jsx
│   │   ├── AlertsPanel.jsx
│   │   ├── OfficeMap.jsx
│   │   └── ConnectionStatus.jsx
│   └── styles/
│       └── index.css
└── package.json
```

### 11.4 Dashboard layout

Recommended screen layout:

```text
 --------------------------------------------------------
| Header: Office Energy Monitor | Live/Disconnected badge |
 --------------------------------------------------------
| Total Power | Today kWh | Active Alerts Count           |
 --------------------------------------------------------
| Office Top View Layout          | Active Alerts Panel       |
|                                 |                           |
 --------------------------------------------------------
| Drawing Room Card | Work Room 1 Card | Work Room 2 Card   |
 --------------------------------------------------------
| Device Status Table / Grid                                |
 --------------------------------------------------------
```

### 11.5 Component details

#### `PowerSummary`

Shows:

- Total current watts
- Today estimated kWh
- Room-wise watts

#### `RoomCard`

For each room:

- Number of fans ON
- Number of lights ON
- Total current watts
- Alert badge if active alert exists

#### `DeviceStatusPanel`

Shows all devices grouped by room:

```text
Drawing Room
- Fan 1: ON, 60W
- Fan 2: OFF, 0W
- Light 1: ON, 15W
```

#### `AlertsPanel`

Shows:

- alert type
- room
- message
- timestamp
- severity

#### `OfficeMap`

Use simple HTML/CSS boxes first. Do not waste too much time building a perfect map.

Example visual idea:

```text
+----------------+----------------+----------------+
| Drawing Room   | Work Room 1    | Work Room 2    |
| 💡 💡 💡       | 💡 💡 💡       | 💡 💡 💡       |
| 🌀 🌀          | 🌀 🌀          | 🌀 🌀          |
+----------------+----------------+----------------+
```

Then improve:

- glowing lights with CSS shadow
- spinning fan icon with CSS animation
- room background gradient based on power level

### 11.6 WebSocket hook behavior

`useLiveOfficeState` should:

1. Fetch initial state from REST API
2. Open WebSocket connection
3. Update state when message arrives
4. Show connection status
5. Reconnect if socket disconnects

Pseudocode:

```javascript
useEffect(() => {
  fetchInitialState();

  const ws = new WebSocket(`${WS_URL}/ws/live`);

  ws.onmessage = (event) => {
    const payload = JSON.parse(event.data);
    setDevices(payload.devices);
    setUsage(payload.usage);
    setAlerts(payload.alerts);
  };

  ws.onclose = () => {
    setConnected(false);
    retryConnection();
  };

  return () => ws.close();
}, []);
```

---

## 12. Discord Bot + AI Agent Plan

### 12.1 Required commands

The statement requires at least:

| Command | Output |
|---|---|
| `!status` | Summary of all rooms |
| `!room <name>` | Status of one room |
| `!usage` | Current total watts and today’s estimated kWh |

### 12.2 Recommended extra commands

Add these if time allows:

| Command | Purpose |
|---|---|
| `!alerts` | Show active alerts |
| `!help` | Show command list |
| `!devices` | Show detailed device list |
| `!energytip` | Ask AI to give a small energy-saving suggestion based on current state |

### 12.3 Bot folder structure

```text
bot/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── backend_client.py
│   ├── commands.py
│   ├── agent/
│   │   ├── office_agent.py
│   │   ├── tools.py
│   │   └── prompts.py
│   └── alert_watcher.py
├── requirements.txt
└── README.md
```

### 12.4 Backend client

The Discord bot should never calculate random fake values. It should call backend endpoints.

```python
class BackendClient:
    async def get_status(self):
        return await self.get("/api/rooms")

    async def get_room(self, room_id):
        return await self.get(f"/api/rooms/{room_id}")

    async def get_usage(self):
        return await self.get("/api/usage")

    async def get_alerts(self):
        return await self.get("/api/alerts")
```

### 12.5 AI agent responsibility

The AI agent should **not** be the source of truth.

The AI agent only:

1. Receives real data from backend
2. Summarizes it naturally
3. Makes friendly wording
4. Avoids hallucinating values

### 12.6 AI agent flow

```text
User sends !usage
    ↓
Command parser identifies usage intent
    ↓
Bot calls backend /api/usage
    ↓
OfficeEnergyAgent receives JSON
    ↓
LLM generates friendly message
    ↓
Bot replies in Discord
```

### 12.7 LLM system prompt

Use a strict prompt:

```text
You are OfficeEnergyAgent, a friendly assistant for an office energy monitoring system.

Rules:
- Use only the JSON data provided.
- Do not invent device counts, watts, rooms, or alerts.
- Keep replies short and human-friendly.
- Mention important alerts clearly.
- If data is missing, say that the backend data is unavailable.
```

### 12.8 Example `!status` response

Raw backend data might say:

```json
{
  "rooms": [
    {
      "name": "Drawing Room",
      "fans_on": 1,
      "lights_on": 2,
      "current_watts": 90
    },
    {
      "name": "Work Room 1",
      "fans_on": 0,
      "lights_on": 0,
      "current_watts": 0
    }
  ]
}
```

Friendly bot response:

```text
Here’s the office right now:

Drawing Room: 1 fan and 2 lights are ON, using about 90W.
Work Room 1: everything is OFF.
Work Room 2: 2 fans and 3 lights are ON, using about 165W.

Looks like Work Room 2 is the main power consumer right now.
```

### 12.9 Fallback without LLM

If LLM quota fails, bot should still work.

```python
try:
    return await llm_generate(data)
except Exception:
    return deterministic_template(data)
```

This is very important during demo.

### 12.10 Proactive alert watcher

Bot background task:

```python
async def alert_watcher():
    while True:
        alerts = await backend.get_unnotified_alerts()
        for alert in alerts:
            await channel.send(format_alert(alert))
            await backend.mark_alert_notified(alert["id"])
        await asyncio.sleep(15)
```

---

## 13. Hardware / Electrical Schematic Plan

### 13.1 What the schematic should prove

The hardware schematic does not need real hardware. It only needs to show that your design makes physical sense.

It should show how a real system could:

- sense whether a light/fan is ON
- optionally measure current draw
- send readings to backend through Wi-Fi

### 13.2 Use a representative one-room circuit

One room has:

- 2 fans
- 3 lights

Build only this one room in Wokwi or Tinkercad.

### 13.3 Recommended Wokwi components

Use:

- ESP32 DevKit
- 5 toggle switches or slide switches
- 3 LEDs for lights
- 2 DC motors or fan indicators for fans
- 5 resistors for LEDs
- Optional relay modules
- Optional ACS712 current sensor module
- Breadboard
- Jumper wires

### 13.4 Safe simulation assumption

Do not show direct mains wiring as if the microcontroller handles AC directly.

Realistic explanation:

- ESP32 works at low voltage.
- Real AC lights/fans would be controlled/sensed through relay modules, optocouplers, or current sensors.
- In simulation, LEDs and DC motors represent actual lights and fans.

### 13.5 Pin mapping table

| Device | Type | ESP32 input pin | ESP32 output pin | Simulated load |
|---|---|---:|---:|---|
| Light 1 | Light | GPIO13 | GPIO23 | LED + resistor |
| Light 2 | Light | GPIO12 | GPIO22 | LED + resistor |
| Light 3 | Light | GPIO14 | GPIO21 | LED + resistor |
| Fan 1 | Fan | GPIO27 | GPIO19 | DC motor / fan indicator |
| Fan 2 | Fan | GPIO26 | GPIO18 | DC motor / fan indicator |
| Room current sensor | Current sensing | ADC GPIO34 | N/A | ACS712 analog output |

### 13.6 Switch wiring

For each switch:

```text
One side of switch → GND
Other side of switch → ESP32 GPIO input
ESP32 input mode → INPUT_PULLUP
```

Meaning:

- Switch open = HIGH = device OFF
- Switch closed = LOW = device ON

This is stable and avoids floating inputs.

### 13.7 LED wiring

For each light LED:

```text
ESP32 output GPIO → 220Ω resistor → LED anode
LED cathode → GND
```

### 13.8 Fan simulation wiring

For DC motor simulation:

```text
ESP32 GPIO → transistor/MOSFET gate/base
Motor positive → external 5V
Motor negative → transistor drain/collector
Transistor source/emitter → GND
Flyback diode across motor
Common GND between ESP32 and motor supply
```

If this is too much for Wokwi, use a fan icon, servo, or LED as a fan indicator and explain that the real implementation would use relay/MOSFET isolation.

### 13.9 Optional current sensor wiring

For ACS712-like current sensor:

```text
ACS712 VCC → 5V
ACS712 GND → GND
ACS712 OUT → ESP32 ADC GPIO34
Load power line passes through ACS712 current path
```

In explanation:

- Current sensor gives analog voltage proportional to current.
- ESP32 reads ADC.
- Backend can estimate watts from current.
- In this hackathon, actual power values are simulated.

### 13.10 Hardware schematic documentation file

Create:

```text
docs/hardware-pin-map.md
```

Include:

- components list
- pin table
- wiring explanation
- safety assumptions
- screenshot/link of Wokwi/Tinkercad schematic

---

## 14. AI Coding Agent Implementation Roadmap

Use your AI coding agent in milestones. Do not ask it to build everything in one prompt.

### Milestone 0 — Repository setup

**Goal:** create clean monorepo.

Prompt to coding agent:

```text
Create a monorepo for an office energy monitoring hackathon project.

Folders:
- backend: FastAPI app
- dashboard: React Vite dashboard
- bot: Discord bot
- docs: diagrams and architecture docs

Add .gitignore, .env.example, root README.md, and setup instructions.
Do not implement business logic yet.
```

Validation:

```bash
tree -L 3
```

Expected:

- clean folder structure
- no secrets committed

---

### Milestone 1 — Backend domain models

**Goal:** implement rooms, devices, usage, alerts models.

Prompt:

```text
In the backend FastAPI project, implement Pydantic models for Room, Device, UsageSummary, RoomUsage, and Alert.

Use 3 rooms:
- drawing: Drawing Room
- work1: Work Room 1
- work2: Work Room 2

Generate devices from config:
- 2 fans per room
- 3 lights per room
- fan rated watts: 60
- light rated watts: 15

Do not hardcode total device count. Calculate it from config.
Add unit tests for generated device count and watts.
```

Validation:

```bash
cd backend
pytest
```

Expected:

- generated device count = 15
- fans = 6
- lights = 9

---

### Milestone 2 — Device state service

**Goal:** create one source of truth.

Prompt:

```text
Implement a DeviceService that stores current device states in memory.

Features:
- initialize all devices as OFF
- get all devices
- get devices by room
- toggle a device
- update last_changed when status changes
- update on_since when device turns ON
- clear on_since when device turns OFF
- calculate current_watts for each device

Expose service methods only. Do not create API endpoints yet.
Add unit tests.
```

Validation:

- toggling a device changes status
- `last_changed` updates only when status changes
- ON device has `current_watts = rated_watts`
- OFF device has `current_watts = 0`

---

### Milestone 3 — Usage service

**Goal:** calculate live power and daily kWh.

Prompt:

```text
Implement UsageService.

Features:
- calculate total current watts
- calculate per-room current watts
- accumulate daily estimated kWh using elapsed seconds and previous total watts
- reset daily usage when date changes
- return UsageSummary object

Add tests for watt calculations and kWh accumulation.
```

Validation example:

```text
If total power is 1000W for 1 hour, usage should increase by 1.0 kWh.
```

---

### Milestone 4 — Alert service

**Goal:** implement required alert logic.

Prompt:

```text
Implement AlertService.

Alert conditions:
1. After-hours devices ON. Office hours are 09:00 to 17:00.
2. All devices in a room have been ON continuously for more than 2 hours.

Requirements:
- create active alerts
- avoid duplicate alerts using a stable alert key
- resolve alerts when condition is no longer true
- store created_at, resolved_at, severity, message, and discord_notified
- add tests for after-hours and all-on-for-2-hours cases
```

Validation:

- after 5 PM, if a room has any device ON, alert appears
- if all room devices ON for 2 hours, alert appears
- duplicate alerts are not created every tick

---

### Milestone 5 — REST API

**Goal:** expose backend data.

Prompt:

```text
Create FastAPI routes:

GET /health
GET /api/devices
GET /api/rooms
GET /api/rooms/{room_id}
GET /api/usage
GET /api/alerts
POST /api/devices/{device_id}/toggle
POST /api/simulator/tick

All data must come from DeviceService, UsageService, and AlertService.
Add error handling for invalid room_id and device_id.
Add API tests using TestClient.
```

Validation:

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000/docs
```

Test endpoints from Swagger UI.

---

### Milestone 6 — Simulator background task

**Goal:** make data dynamic.

Prompt:

```text
Implement SimulatorService.

Features:
- background task starts on FastAPI startup
- every SIMULATOR_TICK_SECONDS, randomly toggles device states
- updates usage service using elapsed time
- evaluates alerts
- supports SIMULATOR_MODE=random and SIMULATOR_MODE=demo
- demo mode should create predictable state changes for video recording
- do not make changes too frequently; keep dashboard readable
```

Validation:

- devices change without manual API calls
- usage changes over time
- alerts appear under simulated conditions

---

### Milestone 7 — WebSocket live updates

**Goal:** dashboard updates without refresh.

Prompt:

```text
Implement a WebSocket endpoint at /ws/live.

Features:
- frontend can connect
- backend sends full current state after connection
- simulator broadcasts state_update payload after every tick
- handle disconnected clients safely
- include devices, usage, alerts, and timestamp in each payload
```

Validation:

Use a WebSocket client or browser console to verify updates arrive live.

---

### Milestone 8 — Dashboard base UI

**Goal:** build minimum required dashboard.

Prompt:

```text
Create a React Vite dashboard for the office energy monitor.

Pages/components:
- Header
- ConnectionStatus
- PowerSummary
- RoomCard
- DeviceStatusPanel
- AlertsPanel

Behavior:
- fetch initial state from REST API
- connect to backend WebSocket
- update UI live when messages arrive
- group devices by room
- show total watts and per-room watts
- show active alerts with timestamps
```

Validation:

- no page refresh required
- UI changes when backend simulator changes state
- power values match backend API

---

### Milestone 9 — Dashboard visual polish + office map

**Goal:** earn UX/bonus marks.

Prompt:

```text
Add a top-view office layout component.

Requirements:
- show Drawing Room, Work Room 1, Work Room 2
- each room shows 2 fans and 3 lights
- lights glow when ON
- fans animate/spin when ON
- room card highlights when power is being used
- alert badge appears on rooms with active alerts
- keep design clean and responsive
```

Validation:

- state changes are visually obvious
- demo looks impressive in video

---

### Milestone 10 — Discord bot commands

**Goal:** implement required bot commands using backend.

Prompt:

```text
Create a Discord bot using discord.py.

Required commands:
- !status
- !room <name>
- !usage

The bot must call the FastAPI backend:
- !status calls /api/rooms
- !room calls /api/rooms/{room_id}
- !usage calls /api/usage

Do not hardcode fake data.
Add friendly deterministic response formatting.
Add .env.example for DISCORD_BOT_TOKEN and BACKEND_BASE_URL.
```

Validation:

- run backend
- run bot
- send commands in Discord
- outputs match dashboard data

---

### Milestone 11 — AI response layer

**Goal:** make bot responses humanized.

Prompt:

```text
Add an optional OfficeEnergyAgent for Discord responses.

Requirements:
- accept command intent and backend JSON data
- use an LLM only to rewrite real data into a friendly concise response
- never invent watts, rooms, devices, or alerts
- include deterministic fallback if LLM fails
- add environment variable LLM_ENABLED=true/false
```

Validation:

- turn off LLM and bot still works
- turn on LLM and responses become friendlier
- values remain accurate

---

### Milestone 12 — Proactive Discord alerts

**Goal:** bonus feature.

Prompt:

```text
Implement proactive Discord alert posting.

Behavior:
- bot runs background alert watcher
- every 15 seconds, call backend for active unnotified alerts
- send new alerts to DISCORD_ALERT_CHANNEL_ID
- mark alert as notified through backend after sending
- never spam duplicate alerts
```

Backend addition:

```text
GET /api/alerts?unnotified=true
POST /api/alerts/{alert_id}/mark-notified
```

Validation:

- trigger after-hours alert
- bot posts once
- bot does not repeat the same alert every loop

---

### Milestone 13 — Diagrams and documentation

**Goal:** satisfy non-code deliverables.

Prompt:

```text
Create documentation files:

docs/architecture.md
docs/hardware-pin-map.md
docs/demo-script.md

In docs/architecture.md, describe:
- simulated device layer
- backend API
- WebSocket
- dashboard
- Discord bot
- AI agent layer
- one source of truth

In docs/hardware-pin-map.md, include:
- representative one-room circuit
- components list
- pin mapping table
- wiring explanation
- safety assumptions

Do not generate Mermaid diagrams. Leave placeholders for draw.io/Excalidraw exported PNG files.
```

Manual task:

- Create `docs/system-diagram.png` in draw.io/Excalidraw.
- Create `docs/hardware-schematic.png` from Wokwi/Tinkercad screenshot.

---

### Milestone 14 — Testing and final demo polish

**Goal:** make it reliable.

Prompt:

```text
Add a final validation checklist and improve README.

README must explain:
- project overview
- architecture
- how to run backend
- how to run dashboard
- how to run Discord bot
- environment variables
- API endpoints
- demo mode
- known ambiguity about 15 vs 18 device count
- screenshots/diagrams
```

Validation:

- fresh clone can run the project
- dashboard works
- bot works
- video demo can be recorded smoothly

---

## 15. Environment Variables

Root `.env.example`:

```env
# Backend
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
SIMULATOR_TICK_SECONDS=7
SIMULATOR_MODE=demo
OFFICE_TIMEZONE=Asia/Dhaka

# Dashboard
VITE_BACKEND_HTTP_URL=http://localhost:8000
VITE_BACKEND_WS_URL=ws://localhost:8000

# Discord Bot
DISCORD_BOT_TOKEN=your_discord_bot_token_here
DISCORD_ALERT_CHANNEL_ID=your_channel_id_here
BACKEND_BASE_URL=http://localhost:8000

# Optional LLM
LLM_ENABLED=false
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Never commit actual `.env`.

---

## 16. Testing Plan

### 16.1 Backend unit tests

Test:

- room config
- device generation
- device toggle
- current watts
- room watts
- total watts
- kWh calculation
- after-hours alert
- all-room-devices-on alert
- duplicate alert prevention

### 16.2 API tests

Test:

- `/health`
- `/api/devices`
- `/api/rooms`
- `/api/rooms/{room_id}`
- `/api/usage`
- `/api/alerts`
- invalid room/device IDs

### 16.3 Dashboard manual tests

Check:

- initial data loads
- WebSocket connects
- live update happens without refresh
- disconnected backend shows error state
- room cards match API values
- alerts show timestamps

### 16.4 Discord bot manual tests

Run:

```text
!status
!room drawing
!room work1
!room work2
!usage
!alerts
```

Verify:

- bot values match dashboard
- bot values change when simulator changes
- no hardcoded responses
- LLM failure does not break commands

### 16.5 Demo test

Before recording:

1. Start backend in demo mode
2. Start dashboard
3. Start bot
4. Open Discord channel
5. Trigger a few state changes
6. Confirm alert appears on dashboard
7. Confirm alert appears in Discord

---

## 17. Video Demo Script

Maximum preferred length: 3 minutes.

### 0:00–0:20 — Intro

Say:

```text
This is our Office Energy Monitor. It tracks simulated lights and fans across three rooms and exposes the same live data to a web dashboard and Discord bot.
```

Show:

- system diagram quickly

### 0:20–1:20 — Dashboard

Show:

- total current power
- per-room breakdown
- device status panel
- office top-view layout
- lights glowing / fans spinning
- alert panel

Say:

```text
The dashboard updates live through WebSocket, so no page refresh is needed.
```

### 1:20–2:10 — Discord bot

Run:

```text
!status
!room work2
!usage
```

Say:

```text
The Discord bot does not use hardcoded data. It calls the same backend API as the dashboard.
```

### 2:10–2:40 — Alert demo

Show:

- after-hours or all-on alert
- proactive Discord alert message

Say:

```text
The alert engine detects abnormal energy usage and can notify Discord proactively.
```

### 2:40–3:00 — Architecture close

Say:

```text
The key design is one source of truth: simulator to backend, then dashboard and bot consume the same state.
```

---

## 18. GitHub README Structure

Your root README should have:

```md
# Office Energy Monitor

## Overview

## Features

## Architecture

## Tech Stack

## Repository Structure

## Device Model

## API Endpoints

## Real-time Dashboard

## Discord Bot Commands

## AI Agent Usage

## Hardware Schematic

## Setup Instructions

### Backend

### Dashboard

### Discord Bot

## Environment Variables

## Demo Mode

## Screenshots

## Known Problem Statement Ambiguity

## Future Improvements
```

---

## 19. Scoring Strategy

The evaluation criteria strongly reward correctness, diagrams, simulation quality, and documentation. Build in this order:

| Priority | Why |
|---|---|
| Backend single source of truth | Required by architecture |
| Dashboard live updates | Highest individual score |
| Dummy data simulator | Required and affects demo quality |
| System diagram | 15%, easy marks if clear |
| Hardware schematic | 15%, easy marks if physically sensible |
| Discord bot | Required, smaller score but very visible |
| README and commits | 15%, do not ignore |
| UI polish | 10%, improves judge impression |

Do not spend all your time on AI. The AI layer is a bonus quality improvement, but the system must work even if the LLM fails.

---

## 20. Suggested Git Commit Plan

Use meaningful commits:

```text
chore: initialize monorepo
feat(backend): add room and device models
feat(backend): implement device state service
feat(backend): add usage calculation
feat(backend): add alert engine
feat(backend): expose REST APIs
feat(backend): add simulator loop
feat(backend): add websocket live updates
feat(dashboard): create live monitoring UI
feat(dashboard): add office map visualization
feat(bot): add discord commands
feat(bot): add ai response generator
feat(bot): add proactive alert watcher
docs: add architecture and hardware schematic docs
docs: add setup guide and demo script
test: add backend service tests
```

This helps the “well structured and documented codebase, commits” score.

---

## 21. Final Implementation Order

If you have limited time, follow this exact order:

1. Backend models and config
2. Device service
3. Usage service
4. Alert service
5. REST APIs
6. Simulator loop
7. WebSocket
8. Dashboard basic UI
9. Dashboard office map
10. Discord bot required commands
11. AI humanized responses
12. Proactive Discord alerts
13. Hardware schematic
14. System diagram
15. README and demo video

This order ensures you always have a working project even if you run out of time.

---

## 22. Final Definition of Done

The project is complete when:

- Dashboard shows all rooms and devices
- Dashboard updates without refresh
- Dashboard shows total and per-room power
- Dashboard shows active alerts with timestamps
- Discord bot answers `!status`, `!room <name>`, and `!usage`
- Bot responses are based on backend data
- Bot can optionally post proactive alerts
- One backend is the source of truth
- Simulator changes data over time
- System diagram is included
- Hardware schematic is included
- README explains setup clearly
- Public GitHub repo is ready
- Demo video shows the whole flow in under 3 minutes

---

## 23. One Master Prompt for Your AI Coding Agent

Use this after you have created the repo and want the agent to build carefully.

```text
You are helping me implement a hackathon project called Office Energy Monitor.

Problem:
Build a simulated office electrical monitoring system. The office has 3 rooms:
- Drawing Room
- Work Room 1
- Work Room 2

Each room has 2 fans and 3 lights. Each fan uses 60W when ON. Each light uses 15W when ON. Device data must be dynamic and include status, power draw, room, and last_changed timestamp.

Architecture:
There must be one backend source of truth. A React dashboard and a Discord bot must both read from this backend. The dashboard must update live without manual refresh. The Discord bot must answer commands using real backend data.

Tech stack:
- Backend: FastAPI, Python, WebSocket
- Dashboard: React + Vite + Tailwind
- Bot: discord.py
- Optional AI layer: LLM only for friendly response wording, never for inventing values

Required backend:
- Device state service
- Simulator background task
- Usage calculation
- Alert engine
- REST API
- WebSocket broadcasting

Required dashboard:
- Live device status grouped by room
- Total power in Watts
- Per-room power breakdown
- Active alerts with timestamps
- Bonus top-view office layout with glowing lights and spinning fans

Required Discord bot:
- !status
- !room <name>
- !usage
- Optional !alerts
- Optional proactive alert channel

Alert rules:
- Devices left ON after office hours, where office hours are 9 AM to 5 PM
- A room where all devices have been ON continuously for more than 2 hours

Important:
- Do not hardcode fake bot responses.
- Bot must call backend APIs.
- Dashboard must use live WebSocket data.
- Keep code modular and testable.
- Add README setup instructions.
- Add .env.example.
- Do not commit secrets.
- Add tests for backend services.
- The problem statement inconsistently mentions 18 devices, but 3 rooms × (2 fans + 3 lights) equals 15. Make device count config-driven and mention this in README.

Implement one milestone at a time. Before each milestone, summarize assumptions, implementation plan, trade-offs, and validation approach.
```

---

## 24. Practical Hackathon Advice

For the best final score:

- Make the dashboard visually impressive but keep the data accurate.
- Make the bot reliable even without LLM.
- Use demo mode so the video goes smoothly.
- Put diagrams in the repo early.
- Write README while building, not at the end.
- Keep commits clean.
- Avoid overengineering database/auth unless needed.
- Do not let the AI agent invent extra device counts or random requirements.
- Always show that dashboard and bot are reading the same backend state.

