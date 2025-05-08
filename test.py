import sys
import httpx
import json

API_KEY: str
MODEL_NAME: str

def respond(query):
    chat_template=f"You are an AI agent, ..."
    print(chat_template)
    headers={
        "Authorization":f"Bearer {API_KEY}",
        "Content-Type":"application/json"
    }
    data={
        "model": MODEL_NAME,
        "messages":[
            {"role":"user", "content":chat_template},
            {"role":"user", "content":query}

        ],
        "stream":True,
        # "temperature": 1.5,
        # "top_p": 1,
        # "max_tokens": 0,
        # "stop": "string",
        # "random_seed": 0,
        # "response_format": {
        # "type": "text",
        # "json_schema": {}
        # },
        # "tools": [
        # {}
        # ],
        # "tool_choice": "auto",
        # "presence_penalty": 0,
        # "frequency_penalty": 0,
        # "n": 1,
        # "prediction": {
        # "type": "content",
        # "content": ""
        # },
        # "parallel_tool_calls": true,
        # "safe_prompt": false
    }

    with httpx.stream("POST", "https://api.mistral.ai/v1/chat/completions", headers=headers, json=data) as response:
        for line in response.iter_lines():
            #print(line)
            try:
                line_json=json.loads(line[5:])   
                print(line_json["choices"][0]["delta"]["content"])
            except Exception as e:
                print(e)

if __name__=="__main__":
    assert len(sys.argv)==2, "Please provide an API key"
    API_KEY=sys.argv[1]
    MODEL_NAME="mistral-small"
    query="Back mir nen Kakao"
    respond(query)