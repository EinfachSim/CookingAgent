from smolagents import Tool
import urllib.parse
import os
import requests as req
class SpoonacularTool(Tool):
    name = "recipe_search_tool"
    description = "This is a tool that searches the Spoonacular API for recipes given a short natural language query like it would have been entered into a search engine."
    inputs = {"dish_description": {"type": "string", "description": "The short natural language query for the desired dish."}}
    output_type = "string"

    def forward(self, dish_description: str) -> str:
        spoonacular_api_key = os.environ["SPOONACULAR_API_KEY"]

        url = f"https://api.spoonacular.com/recipes/complexSearch?apiKey={spoonacular_api_key}&query={urllib.parse.quote(dish_description)}&instructionsRequired=true"

        res = req.get(url)
        if res.status_code != 200: raise Exception("Could not get results from Spoonacular!")
        
        
        print(res.content)

if __name__ == "__main__":
    SpoonacularTool().forward("pasta with steps")
