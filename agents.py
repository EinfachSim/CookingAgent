from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=""):
        self.system_prompt = system_prompt
        if system_prompt == "":
            self.system_prompt = "You are a helpful AI assistant. Please answer questions in a verbose and friendly manner."
        
        self.model = LiteLLMModel(model_id=model_id, api_key=os.environ["MISTRAL_API_KEY"])
        
        self.tools = tools

        ### INITIALIZING MANAGED AGENTS
        spoonacular_agent = ToolCallingAgent(
            tools=[SpoonacularTool()],
            model=self.model,
            max_steps=10,
            name="recipe_search_agent",
            description="Searches recipes based on a natural language query for you.",

        )
        ###

        self.agent = CodeAgent(tools=[], model=self.model, managed_agents=[spoonacular_agent], stream_outputs=True)
    def respond(self, query):
        return self.agent.run(self.system_prompt + query)