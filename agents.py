from smolagents import LiteLLMModel, CodeAgent, WebSearchTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=""):
        self.system_prompt = system_prompt
        if system_prompt == "":
            self.system_prompt = "You are a helpful AI assistant. Please answer questions in a verbose and friendly manner."
        
        self.model = LiteLLMModel(model_id=model_id, api_key=os.environ["MISTRAL_API_KEY"])
        
        self.tools = tools

        self.agent = CodeAgent(tools=[WebSearchTool()], model=self.model, stream_outputs=True)
    def respond(self, query):
        return self.agent.run(self.system_prompt + query)