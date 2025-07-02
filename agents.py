from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool, AversionProfileReadTool, AversionProfileWriteTool, DietProfileReadTool, DietProfileWriteTool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=None):
        self.system_prompt = system_prompt
        if system_prompt is None:
            self.system_prompt = """You are a helpful AI assistant. Your main focus is to help with cooking related questions. 
            You must always first enter any aversions or diets found before searching for recipes. After entering them, call the diet and aversion profiles to assure yourself of the users constraints.

            
            Use the 'recipe_search_agent' for cooking or recipe lookups.
            If a user gives you a long list of ingredients and asks for recipes, the list is usually not supposed to be exhaustive. Choose only a few of the ingredients to include to minimize the
            chances of not finding anything.
            
            Call the 'profile_agent' with the list of excluded ingredients or dietary choices if the user mentions any diet or aversions, allergies or dislikes of a certain ingredient or nutriment. 
            Call the 'profile agent' for reading the diet and aversion profiles. 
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
            tools=[AversionProfileReadTool(), AversionProfileWriteTool(), DietProfileReadTool(), DietProfileWriteTool()],
            model=self.model,
            max_steps=10,
            name="profile_agent",
            description="Saves personal diets aversion, allergies or dislikes of a certain ingredient or nutriment for the user."
                        "Choose the aversion_profile_tool if you find any aversions, allergies or dislikes."
                        "Choose the diet_profile_tool if you find any dietary choices.",
        )


        self.agent = CodeAgent(tools=[], model=self.model, managed_agents=[spoonacular_agent, profile_agent], stream_outputs=True)
    def respond(self, query):
        return self.agent.run("[SYSTEM]" + self.system_prompt + "[USER]" + query)