
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from rag.retrieval import retrieve_context

# Load environment variables from the project root
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH)


def get_chatbot_response(user_input: str):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    # Initialize Gemini
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0
    )

    # Retrieve relevant policy chunks
    documents = retrieve_context(user_input)

    context = "\n\n".join(
        document.page_content for document in documents
    )

    # Ask Gemini to answer using the retrieved context
    prompt = f"""
You are an Enterprise Access and Security Assistant.

Answer the user's question using the policy context below.
If the context does not contain enough information, clearly say so.
Never invent security policies or claim that access has been approved.

Policy context:
{context}

User question:
{user_input}
"""

    response = llm.invoke(prompt)

    return response.content