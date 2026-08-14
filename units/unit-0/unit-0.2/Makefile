# Include environmental profile maps
ifneq (,$(wildcard ./.env))
    include .env
    export
endif

# Fallback structures if env file missing
MODEL_TAG ?= $(OLLAMA_MODEL_TAG)
OLLAMA_CONTAINER = ollama-core-node
AGENT_CONTAINER = agent-execution-node

.PHONY: up down restart pull logs status clean switch

up:
	docker compose up -d --build

down:
	docker compose down

restart:
	docker compose restart

pull:
	docker exec -it $(OLLAMA_CONTAINER) ollama run $(MODEL_TAG)

logs:
	docker logs -f $(AGENT_CONTAINER)

status:
	docker compose ps

clean:
	docker compose down -v
