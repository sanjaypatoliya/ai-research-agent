# Frontend — React

React 18 + TypeScript + Vite + TailwindCSS single-page application. Streams agent responses and live tool call traces from the FastAPI backend via Server-Sent Events, and displays a conversation history sidebar backed by DynamoDB.

<a href="https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f"><img src="../assets/aws-certified-genai-developer-professional.png" alt="AWS Certified Generative AI Developer – Professional" width="100" align="left"></a>

**Built by Sanjay Patoliya**<br>
AWS Certified Generative AI Developer – Professional<br>
[View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

<br clear="left">

---

## UI Layout

```
┌──────────────┬─────────────────────────┬──────────────────┐
│   History    │      Chat Panel (2/3)   │  Agent Trace(1/3)│
│   Sidebar    │                         │                  │
│              │  [Suggestion prompts]   │  → Web Search    │
│ + New Chat   │                         │    "query..."    │
│              │  User: What is RAG?     │  ← Web Search    │
│ Today        │                         │    "result..."   │
│ What is RAG? │  Agent: RAG stands      │                  │
│              │  for...                 │  → arXiv         │
│ Yesterday    │                         │    "query..."    │
│ LangGraph    │  [Input box]  [Send]    │  ← arXiv         │
│              │                         │    "result..."   │
└──────────────┴─────────────────────────┴──────────────────┘
```

---

## Features

| Feature | Description |
|---|---|
| **Streaming responses** | Token-by-token text streaming via SSE |
| **Live agent trace** | See every tool call (web search, Wikipedia, arXiv) in real time |
| **Conversation history** | Sidebar lists past conversations — click to reload, delete to remove |
| **Structured reports** | Assistant answers rendered as markdown with headers and lists |
| **Suggestion prompts** | Pre-built example questions on empty state |
| **Keyboard shortcut** | Enter to send, Shift+Enter for new line |
| **Auto-scroll** | Chat scrolls to latest message automatically |
| **Typing indicator** | Animated dots while agent is generating |

---

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatPanel.tsx        # Chat messages + input box + suggestion prompts
│   │   ├── TracePanel.tsx       # Live agent trace panel (tool calls)
│   │   ├── MessageBubble.tsx    # Individual chat message bubble (markdown rendered)
│   │   ├── TraceStep.tsx        # Single tool call step (start + result)
│   │   └── HistorySidebar.tsx   # Conversation history — list, load, delete
│   ├── hooks/
│   │   ├── useChat.ts           # SSE streaming hook — messages, trace, conversation_id
│   │   └── useConversations.ts  # Conversations CRUD hook — list, load, delete
│   ├── pages/
│   │   └── ChatPage.tsx         # Main layout (sidebar + 2/3 chat + 1/3 trace)
│   ├── tests/
│   │   ├── setup.ts               # jest-dom matchers + scrollIntoView mock
│   │   ├── useChat.test.ts        # Hook tests — SSE streaming, state, conversation_id
│   │   ├── ChatPanel.test.tsx     # Input, send button, keyboard shortcuts
│   │   ├── MessageBubble.test.tsx # User/assistant rendering, typing dots
│   │   ├── TracePanel.test.tsx    # Empty state, streaming indicator, step rendering
│   │   └── TraceStep.test.tsx     # Tool labels, arrows, input/output display
│   └── types/
│       └── index.ts           # Shared TypeScript types (Message, TraceStep, Conversation)
├── .env.example
├── package.json
└── vite.config.ts
```

---

## Local Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

App runs at **http://localhost:5173**

> Make sure the backend is running at `http://localhost:8000` before testing locally.

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8000` |

- **Local dev:** set `VITE_API_URL=http://localhost:8000` in `.env`
- **Production:** leave empty — CloudFront routes `/api/v1/*` to ALB automatically

---

## Running Tests

```bash
cd frontend

# Run all tests (single run)
npm run test

# Watch mode (re-runs on file save)
npm run test:watch

# With coverage report
npm run test:coverage
```

Coverage report is generated in `coverage/` folder. Open `coverage/index.html` in a browser to see line-by-line coverage.

```bash
# Run a specific test file
npx vitest run src/tests/ChatPanel.test.tsx

# Run a single test by name
npx vitest run -t "adds user message immediately"
```

**Test structure:**

| File | What it tests |
|---|---|
| `useChat.test.ts` | Token accumulation, trace steps, conversation_id capture, network errors, fetch call shape |
| `ChatPanel.test.tsx` | Suggestion prompts, send button states, Enter vs Shift+Enter, input clearing |
| `MessageBubble.test.tsx` | User vs assistant rendering, typing dots only for empty assistant messages |
| `TracePanel.test.tsx` | Empty state, "thinking..." indicator while streaming, step rendering |
| `TraceStep.test.tsx` | Web Search / Wikipedia / arXiv labels, arrows, input/output display, unknown tools |

> All tests run in jsdom (simulated browser). `fetch` is mocked in `useChat` tests — no real backend calls are made.

---

## Production Build

```bash
npm run build
```

Output goes to `dist/` — this is what CDK deploys to S3.

---

## Author

**Sanjay Patoliya**

AWS Certified Generative AI Developer – Professional · [View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

- Email: hello@sanjaypatoliya.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
