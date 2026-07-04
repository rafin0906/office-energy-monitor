.PHONY: backend dashboard bot test

backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dashboard:
	cd dashboard && npm run dev

bot:
	cd bot && python -m app.main

test:
	cd backend && pytest -q
