from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("no api key check it bhidu")

Client = genai.Client(api_key = api_key)

def get_chatbot_response(user_input: str) -> str:
    response = Client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_input
    )

    return response.text
