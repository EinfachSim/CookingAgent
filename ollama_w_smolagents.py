"""Based on:
https://www.reddit.com/r/ollama/comments/1j9u6q5/using_ollama_with_smolagents/"""

# Why Ollama? Because the download is much more convenient and just works, the models are compressed, but we don't finetune them.

# Following the manual install mode, Ollama can be installed user-wide and it still works

# before running this, install Ollama, 
# download the model shown in the code,
# run: (path/)ollama serve
# you don't need to run the model before executing this

# it took 10.2GB VRAM

# in case ollama serve thinks it is already running:
# lsof -i :11434 
# kill -9 {PID}


from smolagents import CodeAgent, DuckDuckGoSearchTool, LiteLLMModel

model = LiteLLMModel(
  model_id='ollama_chat/llama3:8b-instruct-q8_0'
)
agent = CodeAgent(tools=[DuckDuckGoSearchTool()], model=model)

agent.run("Who's the chancellor of Germany?'")
