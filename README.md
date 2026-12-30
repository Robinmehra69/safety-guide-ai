# Safety Guide AI

An AI-powered Enterprise Access and Security Assistant built using **RAG, LangGraph, MCP, Human-in-the-Loop (HITL), and FastAPI**.

Safety Guide AI helps users understand enterprise security policies, retrieve employee role information, identify Segregation of Duties (SoD) conflicts, and route sensitive decisions for human review.

## Features

- **Retrieval-Augmented Generation (RAG):** Retrieves relevant policy information from Markdown documents using semantic search.
- **Vector Database:** Uses ChromaDB to store and retrieve document embeddings.
- **LLM Integration:** Uses Google's Gemini 2.5 Flash for AI-generated responses.
- **Agentic Workflow:** Uses LangGraph to classify requests and coordinate different operations.
- **Model Context Protocol (MCP):** Connects the AI agent to tools for employee role lookup and SoD conflict checks.
- **Human-in-the-Loop:** Pauses sensitive access-related requests for human review.
- **REST API:** Exposes functionality through FastAPI.
- **Docker:** Supports containerized deployment and automatic vector database initialization.

## Architecture

```text
                 User
                   |
                   v
              FastAPI
                   |
                   v
             LangGraph Agent
                   |
          Request Classification
                   |
          +--------+---------+
          |                  |
          v                  v
      Policy RAG          MCP Tools
          |                  |
          v                  v
       ChromaDB        Employee Role Lookup
          |             SoD Conflict Check
          |                  |
          +--------+---------+
                   |
                   v
             Gemini LLM
                   |
                   v
          Human-in-the-Loop
                   |
                   v
              Response
```

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| API Framework | FastAPI |
| LLM | Gemini 2.5 Flash |
| Embeddings | Gemini Embedding |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Agent Framework | LangGraph |
| Tool Integration | MCP |
| Containerization | Docker |

## Project Structure

```text
Safety_Guide/
├── agent/
│   └── graph.py
├── app/
│   ├── main.py
│   └── chatbot.py
├── knowledge/
│   ├── access_control_policy.md
│   ├── sod_rules.md
│   └── role_catalog.md
├── mcp_integration/
│   ├── server.py
│   ├── tools.py
│   ├── client.py
│   └── agent_tools.py
├── rag/
│   ├── embedding.py
│   ├── ingestion.py
│   ├── retrieval.py
│   └── vector_store.py
├── tests/
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Robinmehra69/safety-guide-ai.git
cd safety-guide-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Important:** Never commit your `.env` file or expose your API key.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## Run with Docker

### Build the image

```bash
docker build -t safety-guide-ai .
```

### Run the container

```bash
docker run --rm -p 8000:8000 -e GEMINI_API_KEY="your_gemini_api_key" safety-guide-ai
```

The application initializes ChromaDB automatically when the database is empty by loading the policy documents and generating embeddings.

## Example API Usage

### Policy Question

**Endpoint:** `POST /chat`

Request:

```json
{
  "user_input": "Who can approve vendor payments?"
}
```

The assistant retrieves relevant policy information and generates a response using Gemini.

### Employee Role Lookup

```json
{
  "user_input": "Show the roles assigned to EMP001"
}
```

The agent uses an MCP tool to retrieve the fictional employee's role information.

### Segregation of Duties Check

```json
{
  "user_input": "Check whether EMP003 has any SoD conflicts"
}
```

The agent checks the employee's roles and identifies potential conflicts.

### Human-in-the-Loop

Sensitive access-related requests can pause for human review.

The reviewer submits a decision through:

`POST /review`

The current implementation records the simulated review decision. It does not modify real employee permissions.

## Security and Limitations

- Uses fictional employee records and demonstration policies.
- Does not connect to real enterprise identity or access management systems.
- Does not grant, revoke, or modify actual permissions.
- Human review is demonstrated through an API workflow; production-grade reviewer authentication and authorization are not implemented.
- A Gemini API key is required to run the application.

## Future Improvements

- Add automated unit and integration tests.
- Implement reviewer authentication and authorization.
- Add persistent LangGraph checkpoint storage.
- Integrate LLM tracing and observability.
- Deploy to a cloud platform.
- Improve error handling and monitoring.

## Author

**Robin Mehra**

GitHub: https://github.com/Robinmehra69