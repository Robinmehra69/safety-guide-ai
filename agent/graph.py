
import re
import json
import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI

from rag.retrieval import retrieve_context
from mcp_integration.agent_tools import (
    get_employee_roles,
    check_employee_sod,
)


# 1. Define agent state
class AgentState(TypedDict):
    user_input: str
    request_type: str
    employee_id: str
    policy_context: str
    mcp_context: str
    response: str
    needs_human_review: bool
    human_decision: str


# 2. Classify user request
def classify_request(state: AgentState):

    question = state["user_input"].lower()

    employee_match = re.search(
        r"\bEMP\d{3}\b",
        state["user_input"],
        re.IGNORECASE
    )

    employee_id = (
        employee_match.group(0).upper()
        if employee_match else ""
    )

    access_keywords = [
        "grant access",
        "give access",
        "assign role",
        "revoke access",
        "remove access",
        "approve access",
    ]

    sod_keywords = [
        "sod",
        "segregation of duties",
        "conflicting roles",
        "role conflict",
    ]

    role_keywords = [
        "show roles",
        "get roles",
        "employee roles",
        "what roles",
        "roles assigned",
    ]

    if any(word in question for word in sod_keywords):
        request_type = "sod_check"
        needs_review = True

    elif any(word in question for word in access_keywords):
        request_type = "access_request"
        needs_review = True

    elif any(word in question for word in role_keywords):
        request_type = "role_lookup"
        needs_review = False

    else:
        request_type = "policy_question"
        needs_review = False

    return {
        "request_type": request_type,
        "employee_id": employee_id,
        "needs_human_review": needs_review,
        "mcp_context": "",
    }


# 3. Retrieve policies from ChromaDB
def retrieve_policy(state: AgentState):

    documents = retrieve_context(state["user_input"])

    context = "\n\n".join(
        document.page_content for document in documents
    )

    return {"policy_context": context}


# 4. Decide whether MCP is required
def choose_mcp_path(state: AgentState):

    if (
        state["employee_id"]
        and state["request_type"] in [
            "role_lookup",
            "sod_check",
            "access_request",
        ]
    ):
        return "use_mcp"

    return "skip_mcp"


# 5. Call the appropriate MCP tool
async def inspect_employee_with_mcp(state: AgentState):

    employee_id = state["employee_id"]

    try:

        if state["request_type"] == "role_lookup":

            result = await get_employee_roles(employee_id)

        else:

            result = await check_employee_sod(employee_id)

        context = json.dumps(result, indent=2)

    except Exception as exc:

        context = (
            "MCP verification failed. "
            f"Error: {str(exc)}"
        )

    return {"mcp_context": context}


# 6. Generate response using Gemini
def generate_response(state: AgentState):

    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(env_path)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0,
    )

    prompt = f"""
You are an Enterprise Access and Security Assistant.

Request type: {state["request_type"]}

Answer using the supplied policy context and MCP tool results.

Policy context:
{state["policy_context"]}

MCP employee verification results:
{state["mcp_context"]}

User question:
{state["user_input"]}

Rules:
1. Do not invent company policies or employee information.
2. Treat MCP results as the source of employee roles and SoD findings.
3. If MCP verification failed or no employee was identified,
   clearly explain that verification could not be completed.
4. Never claim that access was granted, revoked, or changed.
5. Access requests and SoD concerns require human review.
6. If policy context is insufficient, say so clearly.
7. Explain detected role conflicts clearly.
"""

    result = llm.invoke(prompt)

    content = result.content

    if isinstance(content, list):
        content = "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        )

    return {"response": str(content)}


# 7. Human review
def mark_human_review(state: AgentState):

    decision = interrupt({
        "message": "Human review required",
        "request_type": state["request_type"],
        "recommendation": state["response"],
        "question": "Approve or reject this request?"
    })

    return {
        "human_decision": decision,
        "response": (
            state["response"]
            + f"\n\nHuman review decision recorded: {decision}."
            + "\nNo access changes were made."
        )
    }


# 8. Decide whether human review is required
def choose_next_step(state: AgentState):

    if state["needs_human_review"]:
        return "human_review"

    return "finish"


# 9. Build LangGraph workflow
builder = StateGraph(AgentState)

builder.add_node("classify_request", classify_request)
builder.add_node("retrieve_policy", retrieve_policy)
builder.add_node("inspect_employee_with_mcp", inspect_employee_with_mcp)
builder.add_node("generate_response", generate_response)
builder.add_node("mark_human_review", mark_human_review)

builder.add_edge(START, "classify_request")
builder.add_edge("classify_request", "retrieve_policy")

builder.add_conditional_edges(
    "retrieve_policy",
    choose_mcp_path,
    {
        "use_mcp": "inspect_employee_with_mcp",
        "skip_mcp": "generate_response",
    },
)

builder.add_edge(
    "inspect_employee_with_mcp",
    "generate_response"
)

builder.add_conditional_edges(
    "generate_response",
    choose_next_step,
    {
        "human_review": "mark_human_review",
        "finish": END,
    },
)

builder.add_edge("mark_human_review", END)


# 10. Compile graph with checkpointing
memory = MemorySaver()

agent = builder.compile(
    checkpointer=memory
)
