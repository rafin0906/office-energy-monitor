# Backend

FastAPI backend for the Office Energy Monitor.

## Run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Test

```bash
pytest -q
```

## Main pieces

- `DeviceService`: source-of-truth in-memory device states.
- `UsageService`: current wattage and daily kWh accumulation.
- `AlertService`: after-hours and all-on-too-long alerts.
- `SimulatorService`: dynamic dummy data.
- `WebSocketManager`: live dashboard updates.
