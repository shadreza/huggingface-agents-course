## Unit 0.0: Prerequisites and Local Environment Setup
This unit covers the configuration of the local environment for the Hugging Face Agents Course. According to Step 5 of the [Hugging Face onboarding guide](https://huggingface.co/learn/agents-course/unit0/onboarding), standard instructions require installing Ollama locally, pulling a model, and leveraging LiteLLMModel instead of InferenceClientModel to run agent tasks.
## Installing and Running Ollama with Docker
To maintain a clean host system, this guide deviates from the standard local installation process by utilizing Docker instead. Because this environment will be used across the entire course, these steps will later be abstracted into an automated Makefile command as described in this Ollama setup guide.
## 1. Verify Initial Docker Status
Confirm that the local system has no conflicting containers or images currently active following standard [infrastructure setup](https://docs.datadoghq.com/security/cloud_security_management/setup/ci_cd/) practices:

```
[zoro@shadlab ~]$ docker ps -a
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES

[zoro@shadlab ~]$ docker images
IMAGE   ID             DISK USAGE   CONTENT SIZE   EXTRA
```

## 2. Pull the Ollama Image
Download the latest official Ollama runtime image from Docker Hub to prepare your environment for [downloading models](https://www.arsturn.com/blog/how-to-download-models-in-ollama):

```
docker pull ollama/ollama:latest
```

## 3. Initialize the Ollama Container
Launch the container in detached mode, map the default runtime port, and configure a persistent volume to cache downloaded model weights using this Ollama container pattern:

```
[zoro@shadlab unit-0]$ docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama-container ollama/ollama263528c6e6bd93241dc100dd86e67f2d58ea9f711d4372748689852bd0780d72

[zoro@shadlab unit-0]$ docker ps -a
CONTAINER ID   IMAGE           COMMAND               CREATED         STATUS         PORTS                                             NAMES263528c6e6bd   ollama/ollama   "/bin/ollama serve"   6 seconds ago   Up 6 seconds   0.0.0.0:11434->11434/tcp, [::]:11434->11434/tcp   ollama-container
```

## 4. Verify Server Connectivity
Test the local endpoint connection using curl to verify that your [connector setup](https://learn.microsoft.com/en-us/connectors/custom-connectors/enhanced-connector-sample) is complete and the service is responding correctly to [API diagnostic tools](https://www.cisconetsolutions.com/automated-api-diagnostics-tool/):

```
[zoro@shadlab unit-0]$ curl http://127.0.0
Ollama is running
```

------------------------------
## Executing a Large Language Model Inside the Container
Using the official execution patterns outlined in the Ollama Docker Hub documentation, commands can be routed straight into the running container environment. To download and run the course-recommended qwen2:7b model, run the following command:

```
docker exec -it ollama-container ollama run qwen2:7b
```

This command automatically handles pulling the model files inside the designated storage volume and initiates a terminal interactive chat prompt:

```
[zoro@shadlab unit-0]$ docker exec -it ollama-container ollama run qwen2:7b
>>> What is 2 + 7 ?
The sum of 2 and 7 is 9.

>>> /bye
[zoro@shadlab unit-0]$ 
```

------------------------------
## Utilizing LiteLLMModel Instead of InferenceClientModel## Rationale
According to the Hugging Face Agents onboarding reference, switching to a LiteLLM provider interface provides distinct architectural advantages:

* API Compatibility: It serves as a universal interface for any model runtime that supports the OpenAI chat/completion payload specification.
* Modularity: It allows developers to swap out the InferenceClientModel integration for local providers seamlessly without altering core agent logic as outlined in recent [software modeling patterns](https://www.sciencedirect.com/science/article/pii/S2666990026000315).

## Local Python Dependency Setup (Reference Only)
The standard host execution pattern requires installing the wrapper package using pip:

```
pip install 'smolagents[litellm]'
```

The matching programmatic implementation file is structured as follows:

```
from smolagents import LiteLLMModel
model = LiteLLMModel(
    model_id="ollama_chat/qwen2:7b",    # Target model identifier
    api_base="http://127.0.0.1:11434",  # Local runtime endpoint address
    num_ctx=8192,                       # Context window boundary allocation
)
```

## Next Steps: Full Containerization
To maximize reproducibility, this deployment strategy will avoid running scripts on the bare host machine. The next phase involves leveraging multi-container Docker workflows to manage network requests between the Python execution scripts and the backend Ollama container, inshaALLAH.
