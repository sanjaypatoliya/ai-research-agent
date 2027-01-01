# Backend — FastAPI

Python 3.12 REST API using FastAPI. Runs a LangGraph ReAct agent that searches the web, Wikipedia, and arXiv, streams the reasoning and final answer back to the browser via Server-Sent Events, and persists every conversation to DynamoDB.

<a href="https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f"><img src="../assets/aws-certified-genai-developer-professional.png" alt="AWS Certified Generative AI Developer – Professional" width="100" align="left"></a>

**Built by Sanjay Patoliya**<br>
AWS Certified Generative AI Developer – Professional<br>
[View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

<br clear="left">

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/chat/stream` | Stream agent response + tool trace via SSE |
| GET | `/api/v1/conversations` | List all conversations |
| GET | `/api/v1/conversations/{id}` | Get conversation with full message history |
| DELETE | `/api/v1/conversations/{id}` | Delete a conversation |

### POST `/api/v1/chat/stream`

**Request:**
```json
{ "message": "What is LangGraph and how does it work?", "conversation_id": null }
```

Pass `conversation_id` to continue an existing conversation. Omit it (or pass `null`) to start a new one.

**Response:** `text/event-stream` — a sequence of SSE events:

```
data: {"type": "conversation_id", "conversation_id": "abc-123"}

data: {"type": "trace", "step": "tool_start", "tool": "web_search", "input": "LangGraph"}

data: {"type": "trace", "step": "tool_end", "tool": "web_search", "output": "LangGraph is..."}

data: {"type": "token", "content": "LangGraph is a "}

data: {"type": "token", "content": "framework for building..."}

data: {"type": "done"}
```

| Event type | When | Fields |
|---|---|---|
| `conversation_id` | First event — always | `conversation_id` |
| `trace` + `tool_start` | Agent calls a tool | `tool`, `input` |
| `trace` + `tool_end` | Tool returns result | `tool`, `output` |
| `token` | Agent generates text | `content` |
| `done` | Stream complete | — |
| `error` | Something failed | `message` |

The agent is capped at 25 graph steps per request (about 12 rounds of tool calls). Hitting the cap sends an `error` event asking the user to narrow the question. Any other failure sends a generic message, and the details are logged on the server.

---

## Project Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI entry point, CORS config
│   ├── config.py         # Pydantic Settings (env vars)
│   ├── agent/
│   │   ├── state.py      # AgentState — messages list with add_messages reducer
│   │   ├── tools.py      # Tavily web search + Wikipedia + arXiv tools
│   │   └── graph.py      # LangGraph ReAct agent (StateGraph) + system prompt
│   ├── routers/
│   │   ├── chat.py       # SSE streaming endpoint
│   │   └── conversations.py  # Conversation CRUD endpoints
│   ├── models/
│   │   ├── chat.py       # ChatRequest schema
│   │   └── conversation.py   # ConversationSummary, ConversationDetail schemas
│   └── services/
│       └── dynamodb_service.py  # DynamoDB CRUD (create/list/get/delete/save messages)
├── tests/
│   ├── agent/
│   │   ├── test_graph.py # LangGraph routing and loop limit tests
│   │   ├── test_state.py # AgentState and add_messages reducer tests
│   │   └── test_tools.py # Wikipedia, arXiv tools + get_tools factory tests
│   └── routers/
│       ├── test_chat.py         # /health and /api/v1/chat/stream tests
│       └── test_conversations.py  # Conversation CRUD endpoint tests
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
# Edit .env and fill in your API keys and AWS settings
```

**Step 4 — Create DynamoDB table** (one-time):
```bash
aws dynamodb create-table \
  --table-name ai-research-agent-conversations-dev \
  --attribute-definitions \
    AttributeName=pk,AttributeType=S \
    AttributeName=sk,AttributeType=S \
    AttributeName=entity_type,AttributeType=S \
    AttributeName=updated_at,AttributeType=S \
  --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes '[{"IndexName":"entity-type-index","KeySchema":[{"AttributeName":"entity_type","KeyType":"HASH"},{"AttributeName":"updated_at","KeyType":"RANGE"}],"Projection":{"ProjectionType":"ALL"}}]' \
  --profile ai-research-agent \
  --region us-east-1
```

**Step 5 — Start the API:**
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
| `DYNAMODB_TABLE` | DynamoDB table name | No (default: `ai-research-agent-conversations`) |
| `AWS_REGION` | AWS region for DynamoDB | No (default: `us-east-1`) |
| `AWS_PROFILE` | AWS CLI profile for local dev | No (not needed on ECS — uses task role) |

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

> Tests mock the model, search clients, agent stream and DynamoDB as needed — no real API calls or AWS connections are made during testing.

**Test structure:**

| File | What it tests |
|---|---|
| `test_graph.py` | Tool results return to the agent, run ends without tool calls, loop limit, Wikipedia failure |
| `test_state.py` | `add_messages` appends to history, preserves existing messages |
| `test_tools.py` | Wikipedia found/not found/truncation, arXiv search, `get_tools` returns 3 tools |
| `test_chat.py` | SSE format, conversation_id event, trace events, token events, done/error, input validation |
| `test_conversations.py` | List/get/delete conversation endpoints, 404 handling |

---

## Author

**Sanjay Patoliya**

AWS Certified Generative AI Developer – Professional · [View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

- Email: hello@sanjaypatoliya.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
