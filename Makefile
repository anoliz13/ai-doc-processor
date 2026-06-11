.PHONY: help up down build install test shell logs migrate

help:
	@echo "AI Document Processor - Makefile"
	@echo "--------------------------------"
	@echo "make up        - Start all containers (detached)"
	@echo "make down      - Stop all containers"
	@echo "make build     - Build and start all containers"
	@echo "make install   - Install backend deps, build frontend"
	@echo "make test      - Run backend tests"
	@echo "make shell     - Open shell in API container"
	@echo "make logs      - Tail all container logs"
	@echo "make migrate   - Run Alembic migrations"
	@echo "make makemigrations - Create new migration"
	@echo "make frontend  - Build frontend assets"
	@echo "make clean     - Stop and remove volumes"

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose up -d --build

install: up
	docker compose exec api pip install -r requirements.txt
	docker compose exec api alembic upgrade head
	cd frontend && npm install && npm run build

test:
	docker compose exec api python -m pytest

shell:
	docker compose exec api bash

logs:
	docker compose logs -f

migrate:
	docker compose exec api alembic upgrade head

makemigrations:
	docker compose exec api alembic revision --autogenerate -m "$(msg)"

frontend:
	cd frontend && npm install && npm run build

clean:
	docker compose down -v

restart: down up
