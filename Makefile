.PHONY: setup up down migrate api worker test test-unit test-integration lint

setup:            ## Install backend deps into backend/.venv (needs uv)
	cd backend && uv sync --extra dev

up:               ## Start Postgres + Redis
	docker compose up -d db redis

down:
	docker compose down

migrate:
	cd backend && uv run alembic upgrade head

api:
	cd backend && uv run uvicorn app.main:app --reload

worker:
	cd backend && uv run arq app.workers.worker.WorkerSettings

test-unit:        ## No Docker, no network
	cd backend && uv run pytest tests/unit tests/contract

test-integration: ## Needs `make up`
	cd backend && uv run pytest tests/integration -m integration

test: test-unit

lint:
	cd backend && uv run ruff check . && uv run mypy app
