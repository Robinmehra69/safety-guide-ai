from fastapi import FastAPI
from app.chatbot import get_chatbot_response

app = FastAPI(title="Safety Guide AI", description="An AI-powered safety guide chatbot.", version="1.0.0")

@app.get("/")
def root():
    return {"message": "Safety Guide AI is running!"}

@app.get("/chat")
def chat(user_input: str):
    response = get_chatbot_response(user_input)
    return {"response": response}