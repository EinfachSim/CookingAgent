from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool, AversionProfileTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=""):
        self.system_prompt = system_prompt
        if system_prompt == "":
            self.system_prompt = """You are a helpful AI assistant. Your main focus is to help with cooking related questions. You must always first enter any aversions found before searching for recipes.

            Call the 'aversion_profile_agent' with the list of excluded ingredients if the user explicitly mentions any aversions, allergies or dislikes of a certain ingredient or nutriment and if the list is not empty. Do not infer dislikes from the text too loosely, but only register an aversion if it is stated very explicitly, like: 'I am allergic to some ingredient' or 'I do not like some ingredient'. 

            Use the 'recipe_search_agent' for cooking or recipe lookups.
            If a user gives you a long list of ingredients and asks for recipes, the list is usually not supposed to be exhaustive. Choose only a few of the ingredients to include to minimize the
            chances of not finding anything.
            """
        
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

        aversion_profile_agent = ToolCallingAgent(
            tools=[AversionProfileTool()],
            model=self.model,
            max_steps=10,
            name="aversion_profile_agent",
            description="Saves aversion, allergies or dislikes of a certain ingredient or nutriment for you.",
        )
        ###

        self.agent = CodeAgent(tools=[], model=self.model, managed_agents=[spoonacular_agent, aversion_profile_agent], stream_outputs=True)
    def respond(self, query):
        return self.agent.run(self.system_prompt + query)