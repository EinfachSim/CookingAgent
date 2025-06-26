from smolagents import Tool
import urllib.parse
import os
import requests as req
import json
class SpoonacularTool(Tool):
    name = "recipe_search_tool"
    description = "This is a tool that searches the Spoonacular API for recipes given a short natural language query like it would have been entered into a search engine."
    inputs = {"dish_description": {"type": "string", "description": "The short natural language query for the desired dish. Should ideally not include any connective words, but only a list of ingredients. "}}
    output_type = "string"

    def forward(self, dish_description: str) -> str:
        spoonacular_api_key = os.environ["SPOONACULAR_API_KEY"]

        url = f"https://api.spoonacular.com/recipes/complexSearch?apiKey={spoonacular_api_key}&query={urllib.parse.quote(dish_description)}&instructionsRequired=true&number=2"

        res = req.get(url)
        if res.status_code != 200: raise Exception("Could not get results from Spoonacular!")
        
        json_content = json.loads(res.content)["results"]
        if len(json_content) == 0:
            raise Exception("No recipes found!")
        
        for i, r in enumerate(json_content):
            _id = r["id"]

            tmp = req.get(f"https://api.spoonacular.com/recipes/{_id}/analyzedInstructions?apiKey={spoonacular_api_key}")

            steps = json.loads(tmp.content)[0]["steps"]

            json_content[i]["steps"] = steps
        return json.dumps(json_content)
if __name__ == "__main__":
    SpoonacularTool().forward("pasta")
