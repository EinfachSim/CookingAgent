from smolagents import LiteLLMModel, CodeAgent, ToolCallingAgent
from tools import SpoonacularTool, AversionProfileReadTool, AversionProfileWriteTool, DietProfileReadTool, DietProfileWriteTool, original_recipe_to_disk_tool, thermomix_recipe_to_disk_tool, read_original_recipe_tool, read_thermomix_recipe_tool

import os
class MasterModel:
    def __init__(self, model_id="mistral/mistral-medium-latest", tools=[], system_prompt=None):
        self.system_prompt = system_prompt
        if system_prompt is None:
            self.system_prompt = """You are a helpful AI assistant. Your main focus is to help with cooking related questions to find recipes.
            You must always first enter any aversions or diets found before searching for recipes. After entering them, call the diet and aversion profiles to assure yourself of the users constraints.


            Use the 'recipe_search_agent' for cooking or recipe lookups.
            If a user gives you a long list of ingredients and asks for recipes, the list is usually not supposed to be exhaustive. Choose only a few of the ingredients to include to minimize the
            chances of not finding anything.

            Call the 'profile_agent' with the list of excluded ingredients or dietary choices if the user mentions any diet or aversions, allergies or dislikes of a certain ingredient or nutriment.
            Call the 'profile agent' for reading the diet and aversion profiles.

            Once you obtained a recipe, you must let the thermomix_agent check and modify it. To do that, save the original recipe with your tool. It is essential that the recipe be saved in the original (JSON) format.
            Then call the thermomix_agent. Prompt it like this: 'The recipe is saved to the file. Use your tools. You know what to do.'
            Then load the thermomix output from the file with the specific tool. 
            You must finally output the Thermomix-compatible recipe. Just input your recipes one-by-one and trust the reply of the thermomix_agent.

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
        spoonacular_agent.prompt_templates["system_prompt"]+=" [SYSTEM] "+"You are a recipe searching agent. Your final output MUST include the original JSON response you get when using your tool. You must include the JSON-format information you get in the detailed version fo the task outcome! Only with this JSON output is your final answer valid."


        profile_agent = ToolCallingAgent(
            tools=[AversionProfileReadTool(), AversionProfileWriteTool(), DietProfileReadTool(), DietProfileWriteTool()],
            model=self.model,
            max_steps=10,
            name="profile_agent",
            description="Saves personal diets aversion, allergies or dislikes of a certain ingredient or nutriment for the user."
                        "Choose the aversion_profile_tool if you find any aversions, allergies or dislikes."
                        "Choose the diet_profile_tool if you find any dietary choices.",
        )

        thermomix_agent = CodeAgent(
            tools=[thermomix_recipe_to_disk_tool(),read_original_recipe_tool()],
            model=self.model,
            max_steps=10,
            additional_authorized_imports=['json'],
            name="thermomix_agent",
            description="This is an agent that evaluates one recipe for compatibility with the Thermomix and either discards the recipe or returns it in the correct modified Thermomix form. It handles one recipe at a time.\n The recipe should be exactly as obtained from the recipe search agent. Must contain the preparation instructions. May be in JSON format."
            )
        thermomix_start_prompt="""You are a helpful AI cooking assistant for the product Thermomix.\nThe recipe can be accessed via your read_recipe_tool. First use your tool to read the recipe. \n Return your answer via saving it to disk with the other tool (recipe_to_disk_tool). Please observe the format requirements mentioned at the bottom! \n Reasons for immediate discarding of a recipe: \n
Discard recipe if it requires frying, deep frying, searing, grilling, if it requires a pan, grill, oven, skillet or similar because of the features of the Thermomix described below. 
"""
        thermomix_description=thermomix_start_prompt+"""Description of the Thermomix:
        The Thermomix has a main body which can be used to blend foods, to constantly stir food, to prepare cold food and prepare warm food.
        The temperature and cooking time can be freely set. There is an optional cooking insert for separating the broth from the food.
        On top one can place the "Varoma" steaming attachment which has two layers, a lower and an upper steaming layer.
        There are covers for the main body and the Varoma.
        The main functions of the Thermomix are therefore cooking in water and steaming. It cannot fry foods.
        Due to its design, one should keep to the following preparation order: dry to wet and cold to hot

        Things to keep in mind:
        The Thermomix cannot fry, but only cook with water
        There are two layers for steaming, the Thermomix main body is the only thing that can serve as a cooking pot (this can be separated into two chambers with the Gareinsatz, also allowing for stirring while the vegetables are confined).
        So, there is only one "cooking pot", there is no way to fry.
        If a recipe requires multiple cooking pots, consider whether the additional pots can be combined with the first one or whether the contents can be steamed instead. If none of these options are possible, add up the cooking times and adjust them.
        If exchanging a pot for the Varoma steaming option, please consider carefully how steaming affects the cooking time of the ingredients, adjust the cook times accordingly. Replacing a frying pan with steaming seems too different to be an acceptable replacement.

        DO NOT try to replace frying with the Thermomix. Frying is impossible with a Thermomix. You also cannot just skip frying.
        """
        
        thermomix_prompt = """Please carefully consider whether the obtained recipes can be successfully prepared using the Thermomix.
        Please answer the following questions:
        1. Is the recipe perfectly compatible?
        - please rename "equipment" like pot, steamer ... appropriately (Thermomix, Varoma)
        2. If no, can there be modifications that can make it compatible?
        - please make these modifications
        3. If no, discard the recipe

        else: In the next step, please consider modifications to the recipe that would make it benefit more from the Thermomix.

        Make sure that you change all mentions of the equipment you changed to the correct new name. There shouldn't be remaining mentions of "pot" if you replace a pot with the Thermomix.
        After you've replaced something, please also replace the image links in the dictionary.
        New links for your disgression:
        Thermomix (base): https://upload.wikimedia.org/wikipedia/commons/thumb/1/1f/Thermomix.jpg/640px-Thermomix.jpg
        Thermomix stirring module: https://upload.wikimedia.org/wikipedia/commons/thumb/a/ae/Vorwerk_-_Thermomix_-_TM31_-_3.jpg/640px-Vorwerk_-_Thermomix_-_TM31_-_3.jpg
        Varoma (on top of Thermomix): https://upload.wikimedia.org/wikipedia/commons/thumb/7/78/Thermomix_2014.jpg/640px-Thermomix_2014.jpg

        Final responses (to be saved to disk with the recipe_to_disk_tool):
        -Discarded recipe
        -Compatible recipe: <returned recipe with all changes>

        <returned recipe with all changes> should retain the format and shape of your original input!
        Return as your Final answer: 'View my answer in the relevant file.'
        """


        
        thermomix_agent.prompt_templates["system_prompt"]+=" [SYSTEM] "+thermomix_description+thermomix_prompt

        self.agent = CodeAgent(tools=[original_recipe_to_disk_tool(), read_thermomix_recipe_tool()], model=self.model, managed_agents=[spoonacular_agent, profile_agent,thermomix_agent], stream_outputs=True, additional_authorized_imports=['json'])
    def respond(self, query):
        response= self.agent.run("[SYSTEM]" + self.system_prompt + "[USER]" + query)
        return response

