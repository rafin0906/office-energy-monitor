# Validation Report

Validation performed in the build sandbox.

## Backend tests

Command:

```bash
cd backend
pytest -q
```

Result:

```text
11 passed
```

Covered areas:

- Device generation: 3 rooms × 2 fans + 3 lights = 15 devices
- Fan/light wattage rules
- Device toggle state changes
- Room summary calculation
- Total watts calculation
- kWh accumulation formula
- After-hours alert generation
- All-room-devices-on-for-2-hours alert generation
- Duplicate alert prevention
- Basic API endpoints

## Python syntax validation

Command:

```bash
python -m compileall -q backend/app bot/app
```

Result: passed.

## Backend smoke test

Command:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8912
curl http://127.0.0.1:8912/health
```

Result:

```json
{"ok": true, "service": "office-energy-backend", "device_count": 15}
```

## Dashboard validation

`package.json` was validated with `npm pkg get`. Full `npm install` / browser build was not executed in the sandbox because external package installation may not be available. The dashboard is a standard Vite + React app and should run with:

```bash
cd dashboard
npm install
npm run dev
```

## Discord bot validation

The bot Python files compiled successfully. Live Discord testing requires a real `DISCORD_BOT_TOKEN`, a Discord server, and Message Content Intent enabled.
