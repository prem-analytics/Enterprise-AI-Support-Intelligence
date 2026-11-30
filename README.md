# Enterprise AI Support Intelligence

An AI-powered customer support workflow using two AI agents, business rules, human approval, FastAPI, SQLite, and n8n.

## Architecture

This project uses exactly two AI agents:

1. Customer Intelligence Agent - Ollama qwen3:4b
2. Resolution Strategy Agent - Groq openai/gpt-oss-20b

The backend processes customer enquiries, applies priority and response-quality rules, determines whether human approval is required, and saves support tickets in SQLite.

n8n connects the backend to Gmail for customer enquiries, reviewer notifications, and approved customer responses.

## Technology Stack

- Python
- FastAPI
- Ollama
- Groq API
- SQLite
- SQLAlchemy
- n8n
- Gmail
- Pytest

## Project Structure

- backend/ - FastAPI backend and AI agents
- n8n/ - Exported n8n workflow
- test/ - Automated and manual tests
- data/ - Local database files
- knowledge_base/ - Knowledge base resources
- docs/ - Project documentation

## Prerequisites

- Python 3.10 or later
- Ollama
- Ollama model qwen3:4b
- Groq API key
- n8n
- Gmail OAuth credentials for n8n

## Installation

Clone the repository:

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd Enterprise-AI-Support-Intelligence

Create a virtual environment:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

## Environment Configuration

Create your local environment file:

    Copy-Item .env.example .env

Edit .env and configure:

- GROQ_API_KEY
- GROQ_MODEL
- OLLAMA_BASE_URL
- OLLAMA_MODEL
- SUPPORT_API_KEY
- APPROVAL_REVIEWER_EMAIL

Never upload .env or API keys to GitHub.

## Start Ollama

    ollama pull qwen3:4b

Ensure Ollama is running before starting the backend.

## Start FastAPI

Run from the project root:

    python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

Backend:

    http://127.0.0.1:8000

API documentation:

    http://127.0.0.1:8000/docs

Health endpoint:

    http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Backend health |
| POST | /process | Process customer enquiry |
| GET | /tickets/{ticket_id} | Retrieve support ticket |
| POST | /tickets/{ticket_id}/approval | Record reviewer decision |

Protected endpoints require the x-api-key HTTP header.

## Run Tests

    python -m pytest test -q

## Import n8n Workflow

1. Start n8n.
2. Import n8n/Enterprise_AI_Support_Intelligence_Workflow.json.
3. Configure your own Gmail OAuth credentials.
4. Configure the HTTP Request nodes with your backend URL and x-api-key.
5. Configure the reviewer email consistently.
6. Publish or activate the workflow.
7. Test with a new customer enquiry and reviewer decision.

The exported workflow contains Gmail credential references, not reusable OAuth credentials. Each user must configure their own Gmail credentials.

If n8n and FastAPI run on different machines or in separate containers, configure a backend URL reachable from n8n. The address 127.0.0.1 refers to the local machine or container.

## Security

- Never upload .env or Google OAuth client-secret files.
- Do not commit customer emails or production databases.
- Use your own API keys and Gmail credentials.
- Review the workflow before production use.

## Project Status

Source code, tests, environment template, and exported n8n workflow are included for evaluation and further development.
