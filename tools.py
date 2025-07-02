from smolagents import Tool
import urllib.parse
import os
import requests as req
import json
import threading

class SpoonacularTool(Tool):
    name = "recipe_search_tool"
    description = "This is a tool that searches the Spoonacular API for recipes given a short natural language query and some additional information like ingredients to exclude."
    inputs = {"dish_description": {"type": "string", "description": "The short natural language query for the desired dish. Should ideally not include any connective words, but only a list of ingredients. This should also not be exhaustive, to reduce the chance of not finding anything due to a query that is too specific."},
              }
    output_type = "string"

    def forward(self, dish_description: str) -> str:
        spoonacular_api_key = os.environ["SPOONACULAR_API_KEY"]

        excluded_ingredients_json = AversionProfileReadTool().forward('get')
        excluded_ingredients = json.loads(excluded_ingredients_json)
        print("Excluded Ingredients:     ", excluded_ingredients)

        dietary_choices_json = DietProfileReadTool().forward('get')
        dietary_choices = json.loads(dietary_choices_json)
        print("Dietary Choices:     ", dietary_choices)

        exclude_ingredients_str = ",".join(excluded_ingredients) if excluded_ingredients else ""
        diet_str = ",".join(dietary_choices) if dietary_choices else ""

        url = (f"https://api.spoonacular.com/recipes/complexSearch?apiKey={spoonacular_api_key}"
               f"&query={urllib.parse.quote(dish_description)}"
               f"&excludeIngredients={urllib.parse.quote(','.join(exclude_ingredients_str))}"
               f"&diet={urllib.parse.quote(','.join(diet_str))}"
               f"&instructionsRequired=true&number=2")

        res = req.get(url)
        if res.status_code != 200: raise Exception("Could not get results from Spoonacular!")

        json_content = json.loads(res.content)["results"]
        if len(json_content) == 0:
            return "No recipes found"

        for i, r in enumerate(json_content):
            _id = r["id"]

            tmp = req.get(f"https://api.spoonacular.com/recipes/{_id}/analyzedInstructions?apiKey={spoonacular_api_key}")

            steps = json.loads(tmp.content)[0]["steps"]

            json_content[i]["steps"] = steps
        return json.dumps(json_content)

AVERSION_FILE = os.path.expanduser("~/.recipe_bot/aversions.json")
class AversionProfileWriteTool(Tool):
    _lock = threading.Lock()
    name = "aversion_profile_tool"
    description = (
        "Manages a persistent profile of user aversions (allergies/dislikes)."
        "Detects new aversions and updates a JSON file; provides current list."
    )
    inputs = {
        "aversion": {"type": "string", "description": "Ingredient to add to aversions."}
    }
    output_type = "string"

    def __init__(self):
        super().__init__()
        # Ensure directory exists
        os.makedirs(os.path.dirname(AVERSION_FILE), exist_ok=True)
        if not os.path.exists(AVERSION_FILE):
            with open(AVERSION_FILE, 'w') as f:
                json.dump([], f)

    def forward(self, aversion: str) -> str:
        """
        Add a new ingredient aversion if not already present.
        Returns JSON-stringified list of all aversions.
        """
        with open(AVERSION_FILE, 'r') as f:
            aversions = json.load(f)

        if aversion.lower() not in [a.lower() for a in aversions]:
            aversions.append(aversion)
            with open(AVERSION_FILE, 'w') as f:
                json.dump(aversions, f, indent=2)
        return json.dumps(aversions)

class AversionProfileReadTool(Tool):
    _lock = threading.Lock()
    name = "aversion_profile_read_tool"
    description = "Reads and manages the persistent user aversion profile."
    inputs = {
        "action": {
            "type": "string",
            "description": "Action to perform: 'get' to read profile, 'clear' to reset profile"
        }
    }
    output_type = "string"

    def forward(self, action: str) -> str:
        with self._lock:
            if action == "get":
                with open(AVERSION_FILE, 'r') as f:
                    aversions = json.load(f)
                return json.dumps(aversions)
            elif action == "clear":
                with open(AVERSION_FILE, 'w') as f:
                    json.dump([], f, indent=2)
                return json.dumps([])
            else:
                raise ValueError(f"Unknown action '{action}'")

DIET_FILE = os.path.expanduser("~/.recipe_bot/diet.json")

class DietProfileWriteTool(Tool):
    _lock = threading.Lock()
    name = "diet_profile_tool"
    description = (
        "Manages a persistent profile of user diets. Use if any of the following diets is mentioned: "
        "'vegan', 'vegetarian', 'gluten free'"
    )
    inputs = {
        "diet": {"type": "string", "description": "Dietary choice of the user"}
    }
    output_type = "string"

    def __init__(self):
        super().__init__()
        # Ensure directory exists
        os.makedirs(os.path.dirname(DIET_FILE), exist_ok=True)
        if not os.path.exists(DIET_FILE):
            with open(DIET_FILE, 'w') as f:
                json.dump([], f)

    def forward(self, diet: str) -> str:
        """
        Add a new diet if not already present.
        Returns JSON-stringified list of all diets.
        """
        with open(DIET_FILE, 'r') as f:
            diets = json.load(f)

        if diet.lower() not in [a.lower() for a in diets]:
            diets.append(diet)
            with open(DIET_FILE, 'w') as f:
                json.dump(diets, f, indent=2)
        return json.dumps(diets)

class DietProfileReadTool(Tool):
    _lock = threading.Lock()
    name = "diet_profile_read_tool"
    description = "Reads and manages the persistent user diet profile."
    inputs = {
        "action": {
            "type": "string",
            "description": "Action to perform: 'get' to read profile, 'clear' to reset profile"
        }
    }
    output_type = "string"

    def forward(self, action: str) -> str:
        with self._lock:
            if action == "get":
                with open(DIET_FILE, 'r') as f:
                    diet = json.load(f)
                return json.dumps(diet)
            elif action == "clear":
                with open(DIET_FILE, 'w') as f:
                    json.dump([], f, indent=2)
                return json.dumps([])
            else:
                raise ValueError(f"Unknown action '{action}'")




