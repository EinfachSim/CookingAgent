from smolagents import Tool
import urllib.parse
import os
import requests as req
import json
class SpoonacularTool(Tool):
    name = "recipe_search_tool"
    description = "This is a tool that searches the Spoonacular API for recipes given a short natural language query and some additional information like ingredients to exclude."
    inputs = {"dish_description": {"type": "string", "description": "The short natural language query for the desired dish. Should ideally not include any connective words, but only a list of ingredients. This should also not be exhaustive, to reduce the chance of not finding anything due to a query that is too specific."},
              "excluded_ingredients": {"type": "string", "description": "A comma separated list of ingredients that should not be contained in the recipe."}}
    output_type = "string"

    def forward(self, dish_description: str, excluded_ingredients: str) -> str:
        spoonacular_api_key = os.environ["SPOONACULAR_API_KEY"]

        url = f"https://api.spoonacular.com/recipes/complexSearch?apiKey={spoonacular_api_key}&query={urllib.parse.quote(dish_description)}&excludeIngredients={urllib.parse.quote(excluded_ingredients)}&instructionsRequired=true&number=2"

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
