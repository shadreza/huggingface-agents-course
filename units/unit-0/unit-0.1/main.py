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