# Backend — AI Research Agent API

FastAPI backend powered by LangGraph and Anthropic Claude. Streams agent reasoning and tool calls in real time via Server-Sent Events (SSE).

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/chat/stream` | Stream agent response + trace via SSE |

---

## Project Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI app, CORS, router registration
│   ├── config.py         # Settings from environment variables
│   ├── agent/
│   │   ├── state.py      # LangGraph AgentState definition
│   │   ├── tools.py      # Tavily (web search) + Wikipedia tools
│   │   └── graph.py      # LangGraph ReAct agent graph
│   ├── routers/
│   │   └── chat.py       # SSE streaming endpoint
│   └── models/
│       └── chat.py       # ChatRequest schema
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## Local Setup

### Prerequisites
- Python 3.12+
- Anthropic API key
- Tavily API key (free at https://app.tavily.com)

### Run

```bash
cd backend

# 1. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Edit .env and fill in your API keys

# 4. Start the server
uvicorn app.main:app --reload --port 8000
```

API runs at **http://localhost:8000**

Interactive docs at **http://localhost:8000/docs**

---

## Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic Claude API key |
| `TAVILY_API_KEY` | Tavily web search API key (free tier: 1000 searches/month) |
| `MODEL_NAME` | Claude model to use (default: `claude-sonnet-4-6`) |

---

## How SSE Streaming Works

The `/api/v1/chat/stream` endpoint streams JSON events:

| Event type | When | Payload |
|---|---|---|
| `trace` + `tool_start` | Agent calls a tool | `tool`, `input` |
| `trace` + `tool_end` | Tool returns result | `tool`, `output` |
| `token` | Agent generates text | `content` |
| `done` | Stream complete | — |
| `error` | Something failed | `message` |

---

## Running Tests

```bash
cd backend
source .venv/bin/activate
python3 -m pytest --tb=short -q
```
