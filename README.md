# TSJS Dialog Systems Project

## Installation:
1. `git clone` this repo

2. Create a new virtual environment with python3.10.15 and run `pip install requirements.txt`

3. Make sure you have a valid Mistral API token in the env variable MISTRAL_API_KEY and a valid Spoonacular API token in the env variable SPOONACULAR_API_KEY!

4. If you want to enable speech input, download and unzip a vosk model like `vosk-model-small-en-us-0.15` into the folder `stt_model`. The different models are available for download here: [alphacei.com/vosk/models](https://alphacephei.com/vosk/models).

## Run the web app:
To run the UI in your browser, make sure that everything is installed correctly and run `streamlit run main.py` in your terminal. A browser window with a chat view should open.