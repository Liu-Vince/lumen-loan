# LumenLoan

A FastAPI-based backend service for an AI-driven loan application interface. It provides real-time streaming responses via Server-Sent Events (SSE) and handles structured UI actions through a dedicated endpoint.

## Tech Stack

- **Framework**: FastAPI + Starlette
- **Runtime**: Uvicorn
- **Package Manager**: uv
- **Python**: 3.13+

## Getting Started

### Install Dependencies

```bash
cd backend
uv sync
```

### Run the Server

```bash
uv run uvicorn main:app --reload --port 8000
```

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/chat` | Send a chat message, returns SSE stream |
| POST | `/api/action` | Trigger a UI action, returns SSE stream |

### API Examples

**Chat endpoint:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I want to apply for a loan", "session_id": "demo"}'
```

**Action endpoint:**
```bash
curl -X POST http://localhost:8000/api/action \
  -H "Content-Type: application/json" \
  -d '{"name": "click", "context": {}}'
```

## Project Structure

```
backend/
├── main.py              # FastAPI application entry point
├── agent.py             # Core agent logic (imported by main)
├── a2ui/
│   ├── __init__.py
│   └── builder.py       # A2UI message builder
└── scenarios/
    ├── __init__.py
    ├── products.py      # Product scenarios
    ├── apply.py         # Application flow scenarios
    ├── loans.py         # Loan management scenarios
    └── repayment.py     # Repayment scenarios
```

## Environment Variables

Copy `.env.example` to `.env` and configure as needed.

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic API key for AI calls |