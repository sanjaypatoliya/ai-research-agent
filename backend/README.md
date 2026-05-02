# Backend — FastAPI

Python 3.12 REST API using FastAPI. Runs a LangGraph ReAct agent that searches the web and Wikipedia, then streams the reasoning and final answer back to the browser via Server-Sent Events.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/chat/stream` | Stream agent response + tool trace via SSE |

### POST `/api/v1/chat/stream`

**Request:**
```json
{ "message": "What is LangGraph and how does it work?" }
```

**Response:** `text/event-stream` — a sequence of SSE events:

```
data: {"type": "trace", "step": "tool_start", "tool": "web_search", "input": "LangGraph"}

data: {"type": "trace", "step": "tool_end", "tool": "web_search", "output": "LangGraph is..."}

data: {"type": "token", "content": "LangGraph is a "}

data: {"type": "token", "content": "framework for building..."}

data: {"type": "done"}
```

| Event type | When | Fields |
|---|---|---|
| `trace` + `tool_start` | Agent calls a tool | `tool`, `input` |
| `trace` + `tool_end` | Tool returns result | `tool`, `output` |
| `token` | Agent generates text | `content` |
| `done` | Stream complete | — |
| `error` | Something failed | `message` |

---

## Project Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI entry point, CORS config
│   ├── config.py         # Pydantic Settings (env vars)
│   ├── agent/
│   │   ├── state.py      # AgentState — messages list with add_messages reducer
│   │   ├── tools.py      # Tavily web search + Wikipedia tools
│   │   └── graph.py      # LangGraph ReAct agent (StateGraph)
│   ├── routers/
│   │   └── chat.py       # SSE streaming endpoint
│   └── models/
│       └── chat.py       # ChatRequest schema
├── tests/
│   ├── agent/
│   │   ├── test_state.py # AgentState and add_messages reducer tests
│   │   └── test_tools.py # Wikipedia tool + get_tools factory tests
│   └── routers/
│       └── test_chat.py  # /health and /api/v1/chat/stream tests
├── Dockerfile
├── requirements.txt
├── .env.example
└── pytest.ini
```

---

## Local Setup

**Step 1 — Create virtual environment:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

> Run `source .venv/bin/activate` every time you open a new terminal.

**Step 2 — Install dependencies:**
```bash
pip install -r requirements.txt
```

**Step 3 — Create environment file:**
```bash
cp .env.example .env
# Edit .env and fill in your API keys
```

**Step 4 — Start the API:**
```bash
uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `ANTHROPIC_API_KEY` | Anthropic Claude API key | Yes |
| `TAVILY_API_KEY` | Tavily web search API key (free tier: 1000/month) | Yes |
| `MODEL_NAME` | Claude model to use | No (default: `claude-sonnet-4-6`) |

---

## Running Tests

```bash
cd backend
source .venv/bin/activate

# Run all tests
python3 -m pytest --tb=short -q

# Run with verbose output
python3 -m pytest -v

# Run specific folders
python3 -m pytest tests/agent/ -v
python3 -m pytest tests/routers/ -v

# Run a single test by name
python3 -m pytest -k "test_health_returns_ok" -v

# With coverage report
pip install pytest-cov
python3 -m pytest --cov=app --cov-report=term-missing
```

> Router tests mock `agent.astream_events` — no real API calls to Anthropic or Tavily are made during testing.

**Test structure:**

| File | What it tests |
|---|---|
| `test_state.py` | `add_messages` appends to history, preserves existing messages |
| `test_tools.py` | Wikipedia found/not found/truncation, `get_tools` returns 2 correct tools |
| `test_chat.py` | SSE format, trace events, token events, done/error events, input validation |

---

## Author

**Sanjay Patoliya**

- Email: sbpatoliya@gmail.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
