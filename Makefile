COMPOSE := docker compose

.PHONY: up down logs ps test lint shell migrate llm obs config

up:            ## buduje i uruchamia rdzeń (caddy, api, worker, beat, postgres, redis)
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f --tail=100

ps:
	$(COMPOSE) ps

migrate:
	$(COMPOSE) exec api python manage.py migrate

shell:
	$(COMPOSE) exec api python manage.py shell

test:          ## testy backendu w kontenerze
	$(COMPOSE) run --rm --no-deps api pytest -q

lint:
	$(COMPOSE) run --rm --no-deps api ruff check .

llm:           ## rdzeń + Ollama z GPU (wymaga nvidia-container-toolkit)
	$(COMPOSE) --profile llm up -d

obs:           ## rdzeń + Prometheus i Grafana
	$(COMPOSE) --profile obs up -d

config:        ## sprawdza poprawność docker-compose.yml
	$(COMPOSE) config --quiet && echo "compose OK"
