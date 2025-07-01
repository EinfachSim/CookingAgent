from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool, AversionProfileTool, DietProfileTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=""):
        self.system_prompt = system_prompt
        if system_prompt == "":
            self.system_prompt = """You are a helpful AI assistant. Your main focus is to help with cooking related questions. You must always first enter any aversions found before searching for recipes.

            
            Use the 'recipe_search_agent' for cooking or recipe lookups.
            If a user gives you a long list of ingredients and asks for recipes, the list is usually not supposed to be exhaustive. Choose only a few of the ingredients to include to minimize the
            chances of not finding anything.
            
            Call the 'aversion_profile_agent' with the list of excluded ingredients if the user mentions any aversions, allergies or dislikes of a certain ingredient or nutriment. 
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

        profile_agent = ToolCallingAgent(
            tools=[AversionProfileTool(), DietProfileTool()],
            model=self.model,
            max_steps=10,
            name="profile_agent",
            description="Saves personal diets aversion, allergies or dislikes of a certain ingredient or nutriment for you.",
        )
        ###

        self.agent = CodeAgent(tools=[], model=self.model, managed_agents=[spoonacular_agent, profile_agent], stream_outputs=True)
    def respond(self, query):
        return self.agent.run(self.system_prompt + query)