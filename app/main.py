
from uuid import uuid4
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from langgraph.types import Command
from agent.graph import agent


app = FastAPI(
    title="Safety Guide AI",
    description="An AI-powered safety guide chatbot with RAG, MCP and Human-in-the-Loop.",
    version="1.0.0"
)


# Request models
class ChatRequest(BaseModel):
    user_input: str


class ReviewRequest(BaseModel):
    thread_id: str
    decision: Literal["approve", "reject"]


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Safety Guide AI is running!"
    }


# Chat endpoint
@app.post("/chat")
async def chat(request: ChatRequest):

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "user_input": request.user_input,
        "request_type": "",
        "employee_id": "",
        "policy_context": "",
        "mcp_context": "",
        "response": "",
        "needs_human_review": False,
        "human_decision": "",
    }

    try:
        result = await agent.ainvoke(
            initial_state,
            config=config,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution failed: {str(exc)}"
        ) from exc

    # Check whether human review is required
    if result.get("__interrupt__"):

        return {
            "status": "awaiting_human_review",
            "thread_id": thread_id,
            "request_type": result["request_type"],
            "employee_id": result["employee_id"],
            "response": result["response"],
            "needs_human_review": True,
            "review_details": [
                item.value for item in result["__interrupt__"]
            ],
        }

    return {
        "status": "completed",
        "request_type": result["request_type"],
        "employee_id": result["employee_id"],
        "response": result["response"],
        "needs_human_review": False,
    }


# Human review endpoint
@app.post("/review")
async def review(request: ReviewRequest):

    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    }

    try:
        result = await agent.ainvoke(
            Command(resume=request.decision),
            config=config,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not resume this review. "
                "Check the thread ID and pending review status."
            )
        ) from exc

    return {
        "status": "review_recorded",
        "thread_id": request.thread_id,
        "decision": result.get("human_decision"),
        "response": result.get("response"),
        "access_changed": False,
    }
