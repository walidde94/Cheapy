.PHONY: backend-dev frontend-dev test lint format

backend-dev:
	cd backend && uvicorn app.main:app --reload

frontend-dev:
	cd frontend && npm run dev

test:
	cd backend && pytest

lint:
	ruff check backend && black --check backend

format:
	black backend
