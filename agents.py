from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool, AversionProfileReadTool, AversionProfileWriteTool, DietProfileReadTool, \
    DietProfileWriteTool, ThermomixConversionTool
import os
import json

class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=None):
        self.system_prompt = system_prompt
        if system_prompt is None:
            self.system_prompt = """You are a helpful AI assistant. Your main focus is to help with cooking-related questions.
            You must always first enter any aversions or diets found before searching for recipes. After entering them, call the diet and aversion profiles to assure yourself of the user's constraints.

            Workflow:
            1. Use the 'profile_agent' to save or read user dietary profiles (aversions, allergies, diets).
            2. Use the 'recipe_search_agent' for cooking or recipe lookups. The output of this agent will be a JSON string.
            3. After a recipe has been successfully found:
               a) Parse the JSON to extract the instructions
               b) Combine the instructions into a single string
               c) Pass that string to the 'thermomix_conversion_agent' as the 'recipe_text' argument.
            4. When you receive the conversion from the 'thermomix_conversion_agent', present it to the user.

            If a user gives you a long list of ingredients and asks for recipes, the list is usually not supposed to be exhaustive. Choose only a few of the ingredients to include to maximize recipe discovery.
            """
        self.model = LiteLLMModel(model_id=model_id, api_key=os.environ["MISTRAL_API_KEY"])

        # Initialize agents
        spoonacular_agent = ToolCallingAgent(
            tools=[SpoonacularTool()],
            model=self.model,
            max_steps=10,
            name="recipe_search_agent",
            description="Searches for standard recipes based on a natural language query.",
        )

        profile_agent = ToolCallingAgent(
            tools=[AversionProfileReadTool(), AversionProfileWriteTool(),
                   DietProfileReadTool(), DietProfileWriteTool()],
            model=self.model,
            max_steps=10,
            name="profile_agent",
            description="Manages user dietary profiles (aversions, allergies, diets)."
        )

        thermomix_agent = ToolCallingAgent(
            tools=[ThermomixConversionTool()],
            model=self.model,
            max_steps=5,
            name="thermomix_conversion_agent",
            description="Converts standard recipe instructions to Thermomix format."
        )

        self.agent = CodeAgent(
            tools=[],
            model=self.model,
            managed_agents=[spoonacular_agent, profile_agent, thermomix_agent],
            stream_outputs=True
        )

    def respond(self, query):
        return self.agent.run("[SYSTEM]" + self.system_prompt + "[USER]" + query)