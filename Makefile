.PHONY: help setup validate install dev up down logs build test lint format migrate seed security clean

help:
	@echo "OpsPilot AI - common commands"
	@echo "  make setup        Run setup script (env + dependencies)"
	@echo "  make validate     Check environment and prerequisites"
	@echo "  make install      Install frontend and backend dependencies"
	@echo "  make dev          Start local dev infra services"
	@echo "  make up           Start full stack with Docker Compose"
	@echo "  make down         Stop Docker Compose stack"
	@echo "  make logs         Tail Docker Compose logs"
	@echo "  make build        Build Docker images"
	@echo "  make test         Run all tests (backend, ai-engine, frontend build)"
	@echo "  make lint         Run linters"
	@echo "  make format       Format code"
	@echo "  make migrate      Run database migrations"
	@echo "  make seed         Seed demo data (labeled/idempotent)"
	@echo "  make security     Run local security scans (where tools available)"
	@echo "  make clean        Remove local caches and build artifacts"

setup:
	./scripts/setup.sh

validate:
	./scripts/validate.sh

install:
	./scripts/setup.sh

dev:
	./scripts/dev.sh

up:
	./scripts/up.sh

down:
	./scripts/down.sh

logs:
	docker compose logs -f || docker-compose logs -f

build:
	docker compose build || docker-compose build

test:
	./scripts/test.sh

lint:
	cd backend && (../backend/.venv/bin/ruff check . || ruff check .)
	cd ai-engine && (../ai-engine/.venv/bin/ruff check . || ruff check . || true)
	cd frontend && npm run lint || true

format:
	cd backend && (../backend/.venv/bin/ruff format . || ruff format .)
	cd ai-engine && (../ai-engine/.venv/bin/ruff format . || ruff format . || true)
	cd frontend && npm run format || true

migrate:
	./scripts/migrate.sh

seed:
	cd backend && PYTHONPATH=. (.venv/bin/python -m app.db.seed || python3 -m app.db.seed)

security:
	./scripts/security-scan.sh

clean:
	./scripts/clean.sh
