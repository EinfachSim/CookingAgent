from smolagents import LiteLLMModel, CodeAgent, WebSearchTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[]):
        self.model = LiteLLMModel(model_id=model_id, api_key=os.environ["MISTRAL_API_KEY"])
        self.tools = tools
        self.agent = CodeAgent(tools=[WebSearchTool()], model=self.model, stream_outputs=True)
    def respond(self, query):
        return self.agent.run(query)