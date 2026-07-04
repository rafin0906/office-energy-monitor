# 3-Minute Demo Script

## 0:00–0:20 — Intro

> This is our Office Energy Monitor. It tracks simulated lights and fans across three office rooms and exposes the same live data to a web dashboard and Discord bot.

Show the architecture diagram quickly.

## 0:20–1:20 — Dashboard

Show:

- total current power
- per-room breakdown
- device status panel
- top-view office layout
- lights glowing and fans spinning
- active alert panel

Say:

> The dashboard updates live through WebSocket, so no manual refresh is needed.

## 1:20–2:10 — Discord Bot

Run:

```text
!status
!room work2
!usage
```

Say:

> The bot does not use hardcoded values. It calls the same FastAPI backend as the dashboard.

## 2:10–2:40 — Alerts

Click dashboard demo buttons or run:

```bash
curl -X POST http://localhost:8000/api/demo/after-hours
curl -X POST http://localhost:8000/api/demo/all-on-long
```

Show alert appearing in dashboard and optionally Discord.

## 2:40–3:00 — Close

> The core design is one source of truth: simulated device layer to backend, then dashboard and Discord bot consume the same state.
