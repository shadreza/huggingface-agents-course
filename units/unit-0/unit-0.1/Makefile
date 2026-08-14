# Variables
MODEL ?= qwen2:7b
OLLAMA_CONTAINER = ollama-core-node
AGENT_CONTAINER = agent-execution-node

.PHONY: up down restart pull logs status clean help

help:
	@echo "Available automation shortcuts:"
	@echo "  make up          - Build and start all services in detached mode"
	@echo "  make down        - Tear down all running cluster services"
	@echo "  make restart     - Restart the runtime stack"
	@echo "  make pull        - Pull the designated LLM model inside Ollama (Default: qwen2:7b)"
	@echo "  make logs        - Follow logs from the Python agent node"
	@echo "  make status      - Display operational states of stack containers"
	@echo "  make clean       - Purge containers and clear cached model storage volumes"

up:
	docker compose up -d --build

down:
	docker compose down

restart:
	docker compose restart

pull:
	docker exec -it $(OLLAMA_CONTAINER) ollama run $(MODEL)

logs:
	docker logs -f $(AGENT_CONTAINER)

status:
	docker compose ps

clean:
	docker compose down -v
