COMPOSE = docker compose -f docker-compose.dev.yml

.PHONY: up down logs lint fmt test seed

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

lint:
	$(COMPOSE) run --rm app bash -lc "ruff check app && mypy app"
	$(COMPOSE) run --rm web npm run lint

fmt:
	$(COMPOSE) run --rm app bash -lc "ruff check --fix app && black app"
	$(COMPOSE) run --rm web npx prettier --write .

test:
	$(COMPOSE) run --rm app pytest

seed:
	$(COMPOSE) run --rm app python app/seed.py
