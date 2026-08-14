# Unit 0.2: Dynamic Model Switching and Configuration via Environment Files
This unit covers moving from hardcoded configurations to a completely decoupled and automated setup. Keeping model definitions typed inside a docker-compose.yml file makes changing configurations difficult.
The industry standard approach uses a dedicated .env file alongside an expanded Makefile orchestration engine. This setup allows you to switch local models instantly without modifying your core code structure, a pattern widely covered in [Docker Compose multi-container application tutorials](https://tech-insider.org/docker-compose-tutorial-multi-container-apps-2026/).

## Project Structure
Update your project workspace layout to include the configuration tracking file:

```
unit-0.2/
├── .env
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── main.py
```

------------------------------
## 1. Centralized Environment Configuration
Instead of writing target choices inside code loops, store them as key-value pairs inside a .env file. Docker Compose automatically detects this file in its root execution path and injects the variables directly into your services. This maps precisely to standard workflows for managing Docker run environment variables, orchestrating multi-service AI applications locally, structuring [database containers](https://www.webdong.dev/en/post/getting-started-with-docker-and-building-postgres/), and setting up [collector pipelines](https://signoz.io/blog/otel-collector-docker/).

### Create the Environment File (.env)
Create a file named .env and paste your desired model configurations. To swap models later, you only need to modify these text values:

```
# Core cluster configuration configuration settings
OLLAMA_MODEL_TAG=qwen2:7b
OLLAMA_MODEL_ID=ollama_chat/qwen2:7b

# Alternative layout options for resource constrained systems:
# OLLAMA_MODEL_TAG=MichelRosselli/bonsai-27b:latest
# OLLAMA_MODEL_ID=ollama_chat/MichelRosselli/bonsai-27b:latest
```

------------------------------
## 2. Dynamic Orchestration Blueprint## Updated Configuration Layout (docker-compose.yml)
Modify the environmental keys inside your service description block to use standard Docker variable expansion syntax (${VARIABLE_NAME}). This allows Docker Compose to parse settings dynamically from your .env file on startup. This design follows best practices seen in [multi-service orchestration guides](https://blog.devops.dev/mastering-net-aspire-applications-with-docker-compose-a-step-by-step-guide-f0359ba0617a) and production CMS Docker deployments:

```
version: '3.8'

networks:
  agent_mesh:
    driver: bridge

volumes:
  ollama_storage_volume:
    name: production_ollama_weights

services:
  ollama-service:
    image: ollama/ollama:latest
    container_name: ollama-core-node
    networks:
      - agent_mesh
    ports:
      - "11434:11434"
    volumes:
      - ollama_storage_volume:/root/.ollama
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 5s
      timeout: 3s
      retries: 5
      start_period: 5s

  agent-runtime:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: agent-execution-node
    networks:
      - agent_mesh
    environment:
      - OLLAMA_API_BASE=http://ollama-service:11434
      - OLLAMA_MODEL=${OLLAMA_MODEL_ID}
    depends_on:
      ollama-service:
        condition: service_healthy
    restart: on-failure
```

------------------------------
## 3. Automation Engine Adjustments

### Updated Workspace Build Controller (Makefile)
Update your Makefile to read configuration properties straight out of your central .env file. This lets you execute model tasks using simple commands like make pull or make run without needing to specify explicit model parameters in your terminal. For standard structuring of variables inside project files, see [technical documentation architectures](https://unitapedia.univ-unita.eu/index.php/Documentation):

```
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
```

------------------------------
## 4. REST of the Setup
So in this version we have new `.env`, `Makefile` and `docker-compose.yml`. The other files are same as `unit-0.1`

------------------------------
## 5. Simplified Operations Workflow
With these file changes applied, your model switching workflow is down to three clean terminal actions:

### Step 1: Select Your Model Target
Open your .env file and set the properties to match your preferred model target (e.g., swapping to a low-bit runtime format), following the structural patterns used in advanced AI platform deployment logs:

```
OLLAMA_MODEL_TAG=MichelRosselli/bonsai-27b:latest
OLLAMA_MODEL_ID=ollama_chat/MichelRosselli/bonsai-27b:latest
```

### Step 2: Build the Stack
We have to run build the entire stack with images and new flow

```
[zoro@shadlab unit-0.2]$ make up
[+] up 4/4
 ✔ Image unit-02-agent-runtime    Built                                   0.1s
 ✔ Network unit-02_agent_mesh     Created                                 0.0s
 ✔ Container ollama-core-node     Healthy                                 5.7s
 ✔ Container agent-execution-node Started                                 5.8s
```

### Step 3: Seed the Model Cache
Run the automated pull sequence. The Makefile reads the OLLAMA_MODEL_TAG directly from your .env file and executes the download process inside the target container node:

```
[zoro@shadlab unit-0.2]$ make pull
pulling lm weights layer... 
download complete 
success
```

### Step 4: Initialize the Agent Run
Launch the application. Docker Compose updates your agent container configuration automatically using your new .env settings. This process closely mirrors standard workflows for launching [isolated application panel containers](https://openpanel.com/docs/panel/containers/), initializing [vLLM docker deployment nodes](https://inference.net/content/vllm-docker-deployment/), and spinning up [federated multi-container system daemons](https://docs.mobilizon.org/3.%20System%20administration/install/docker/):

```
[zoro@shadlab unit-0.2]$ make up
[zoro@shadlab unit-0.2]$ make logs
Initializing connection to isolated Ollama cluster...
Executing payload execution against: ollama_chat/MichelRosselli/bonsai-27b:latest
Agent Execution Output: The sum of 2 and 7 is 9.
```

```
>>> what is 2 + 2
2 + 2 equals 4.

>>> how many verses are there in the quran ?
The Quran has a total of 6,236 verses.
```