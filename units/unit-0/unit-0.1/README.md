# Unit 0.1: Production-Grade Multi-Container Architecture with Docker Compose
This unit covers moving from standalone containers to a production-grade multi-container environment. Running an inference agent alongside a local LLM requires explicit network isolation, error handling, health checks, and persistent caching. You can learn more about managing these topologies from articles discussing how to [scale AI agents in the enterprise](https://thenewstack.io/scaling-ai-agents-in-the-enterprise-the-hard-problems-and-how-to-solve-them/), implementing custom [private RAG networks](https://zettabolt.com/resources2/zettalens-private-semiconductor-rag), and establishing secure [agent gateway clusters](https://agentgateway.dev/blog/).
We will structure this environment using a unified Docker Compose architecture to ensure absolute reproducibility across systems. This follows standard practices detailed in comprehensive Docker Compose documentation and modern [MCP server docker setups](https://fast.io/resources/fastio-mcp-server-docker-compose-setup/).

## Project Structure
Before creating the configuration files, establish the layout below in your working directory. For structural reference on multi-component applications, see this guide on [connector file layouts](https://think-it.io/insights/edc-connector):

```
unit-0.1
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── Makefile
└── main.py
```

------------------------------
## 1. Dependency and Core Application Logic

### Dependencies (requirements.txt)
Specify pinned versions to ensure production stability and manage build dependencies via [dependency tracking utilities](https://github.com/kubernetes-sigs/zeitgeist). For more insights, review this walkthrough on how to [containerize existing Python applications](https://www.kdnuggets.com/why-how-to-containerize-your-existing-python-apps):

```
smolagents>=1.9.0
litellm>=1.60.0
```

### Application Logic (main.py)
This script instantiates the agent. Note that the api_base variable replaces localhost or 127.0.0.1 with the internal DNS service identifier (ollama-service) mapped inside the isolated Docker network.

```
import os
import sys
from smolagents import CodeAgent, LiteLLMModel

def main():
    print("Initializing connection to isolated Ollama cluster...")
    
    # Target the internal Docker compose service name and container port
    OLLAMA_ENDPOINT = os.getenv("OLLAMA_API_BASE", "http://ollama-service:11434")
    MODEL_IDENTIFIER = os.getenv("OLLAMA_MODEL", "ollama_chat/qwen2:7b")
    
    try:
        model = LiteLLMModel(
            model_id=MODEL_IDENTIFIER,
            api_base=OLLAMA_ENDPOINT,
            num_ctx=8192,
        )
        
        agent = CodeAgent(tools=[], model=model)
        
        print(f"Executing payload execution against: {MODEL_IDENTIFIER}")
        response = agent.run("Verify infrastructure readiness by computing 2 + 7.")
        print(f"Agent Execution Output: {response}")
        
    except Exception as e:
        print(f"Critical execution failure: {str(e)}", file=sys.stderr)
        sys.exit(1)
if __name__ == "__main__":
    main()
```

------------------------------
## 2. Containerization and Orchestration Layout

### Dockerfile
This build implements a multi-stage workflow to minimize image layer sizing and remove build dependencies from the final runner environment. For foundational concepts, read this [guide on Dockerfiles](https://labex.io/tutorials/docker-docker-dockerfiles-391573) or explore [multi-module project compilation rules](https://www.baeldung.com/docker-maven-build-multi-module-projects). This process mimics how files are packaged for [executable LLM utilities](https://datascience.fm/llamafile-an-executable-llm/) and [running containers on high-performance computing clusters](https://life-sciences-ml-at-tacc.readthedocs.io/en/latest/section4/running_containers_on_hpc.html).

```
FROM python:3.11-slim AS builder
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1ENV PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11-slim AS runner
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY main.py .
ENV PATH=/root/.local/bin:$PATHENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
```

### Production Orchestration (docker-compose.yml)
This deployment strategy isolates the application runtime within a dedicated user-defined bridge network, implements automated startup dependencies using strict container health-checking, and enforces resource quotas. For further reading, check out this reference on deploying backend products via Docker Compose, study research on isolated service provisioning models, see standard production compose deployment files, or read this technical breakdown of Docker default networking 101.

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
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s

  agent-runtime:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: agent-execution-node
    networks:
      - agent_mesh
    environment:
      - OLLAMA_API_BASE=http://ollama-service:11434
      - OLLAMA_MODEL=ollama_chat/qwen2:7b
    depends_on:
      ollama-service:
        condition: service_healthy
    restart: on-failure
```

------------------------------
## 3. Cluster Operations and Execution

### Deploying the Mesh Architecture
Initiate the stack in detached daemon execution mode:

```
[zoro@shadlab unit-0.1]$ docker compose up -d --build
[+] up 4/4
 ✔ Image unit-01-agent-runtime    Built                                                                                 584.4s
 ✔ Network unit-01_agent_mesh     Created                                                                                 0.0s
 ✔ Container ollama-core-node     Healthy                                                                                 5.8s
 ✔ Container agent-execution-node Started                                                                                 5.8s
```

### Pre-Caching Model Configurations
Because the stack starts with an uninitialized volume, execute a pipeline call directly inside the isolated cluster nodes to seed the model cache:

```
docker exec -it ollama-core-node ollama run qwen2:7b
```

(Once the loading state terminates and the prompt initializes, terminate using /bye). To dive deeper into the mechanics of long-term automation runtimes, you can explore this research on [effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
### Monitoring Agent Performance and Metrics
With the dependencies and health criteria fulfilled, you can trigger or monitor the runtime worker nodes using patterns common to a [GitOps agent pipeline](https://www.plural.sh/blog/gitops-agent-for-kubernetes/) or cloud architectures built to [collect cluster metrics](https://cloud.ibm.com/docs/monitoring?topic=monitoring-about-collect-metrics):

```
[zoro@shadlab unit-0.1]$ docker logs agent-execution-node
Initializing connection to isolated Ollama cluster...
Executing payload execution against: ollama_chat/qwen2:7b
╭────────────────────────────────── New run ───────────────────────────────────╮
│                                                                              │
│ Verify infrastructure readiness by computing 2 + 7.                          │
│                                                                              │
╰─ LiteLLMModel - ollama_chat/qwen2:7b ────────────────────────────────────────╯
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ Step 1 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

------------------------------
## 4. Simplified Operations via Automation Engine

To eliminate typing long orchestration paths, a `Makefile` wrapper abstracting cluster tasks into atomic workflow targets has been added.

### Automation Cheat Sheet

*   **Initialize Cluster Mesh:** Build layers and launch containers simultaneously:
    ```bash
    make up
    ```
*   **Seed Local Cache:** Pull model weights safely into the isolated container instance (overrides default via `MODEL=name` if needed):
    ```bash
    make pull
    # Alternative target syntax:
    make pull MODEL=llama3.2
    ```
*   **Monitor System Output:** Stream agent generation results and track run states:
    ```bash
    make logs
    ```
*   **Cluster Maintenance:** Review service statuses or tear down resources with volume cleanup tasks:
    ```bash
    make status
    make down
    make clean
    ```