# Frontend — React

React 18 + TypeScript + Vite + TailwindCSS single-page application. Streams agent responses and live tool call traces from the FastAPI backend via Server-Sent Events.

---

## UI Layout

```
┌─────────────────────────┬──────────────────┐
│      Chat Panel (2/3)   │  Agent Trace(1/3)│
│                         │                  │
│  [Suggestion prompts]   │  → Web Search    │
│                         │    "query..."    │
│  User: What is RAG?     │  ← Web Search    │
│                         │    "result..."   │
│  Agent: RAG stands      │                  │
│  for...                 │  → Wikipedia     │
│                         │    "query..."    │
│  [Input box]  [Send]    │  ← Wikipedia     │
│                         │    "result..."   │
└─────────────────────────┴──────────────────┘
```

---

## Features

| Feature | Description |
|---|---|
| **Streaming responses** | Token-by-token text streaming via SSE |
| **Live agent trace** | See every tool call (web search, Wikipedia) in real time |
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
│   │   ├── ChatPanel.tsx      # Chat messages + input box + suggestion prompts
│   │   ├── TracePanel.tsx     # Live agent trace panel (tool calls)
│   │   ├── MessageBubble.tsx  # Individual chat message bubble
│   │   └── TraceStep.tsx      # Single tool call step (start + result)
│   ├── hooks/
│   │   └── useChat.ts         # SSE streaming hook — messages + trace state
│   ├── pages/
│   │   └── ChatPage.tsx       # Main layout (2/3 chat + 1/3 trace)
│   ├── tests/
│   │   ├── setup.ts               # jest-dom matchers + scrollIntoView mock
│   │   ├── useChat.test.ts        # Hook tests — SSE streaming, state
│   │   ├── ChatPanel.test.tsx     # Input, send button, keyboard shortcuts
│   │   ├── MessageBubble.test.tsx # User/assistant rendering, typing dots
│   │   ├── TracePanel.test.tsx    # Empty state, streaming indicator
│   │   └── TraceStep.test.tsx     # Tool labels, arrows, input/output display
│   └── types/
│       └── index.ts           # Shared TypeScript types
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
| `useChat.test.ts` | Token accumulation, trace steps, network errors, fetch call shape |
| `ChatPanel.test.tsx` | Suggestion prompts, send button states, Enter vs Shift+Enter, input clearing |
| `MessageBubble.test.tsx` | User vs assistant rendering, typing dots only for empty assistant messages |
| `TracePanel.test.tsx` | Empty state, "thinking..." indicator while streaming, step rendering |
| `TraceStep.test.tsx` | Web Search / Wikipedia labels, arrows, input/output display, unknown tools |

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

- Email: sbpatoliya@gmail.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
