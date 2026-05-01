# Frontend — AI Research Agent Dashboard

React frontend with a split-panel layout — chat on the left, live agent trace on the right. Streams responses and tool call steps in real time via SSE.

---

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatPanel.tsx      # Chat messages + input box with suggestion prompts
│   │   ├── TracePanel.tsx     # Live agent trace panel (tool calls)
│   │   ├── MessageBubble.tsx  # Individual chat message bubble
│   │   └── TraceStep.tsx      # Single tool call step (start + result)
│   ├── hooks/
│   │   └── useChat.ts         # SSE streaming hook — manages messages + trace state
│   ├── pages/
│   │   └── ChatPage.tsx       # Main page layout (2/3 chat + 1/3 trace)
│   └── types/
│       └── index.ts           # Shared TypeScript types
├── .env.example
├── package.json
└── vite.config.ts
```

---

## Local Setup

### Prerequisites
- Node.js 18+
- Backend running on port 8000

### Run

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Set up environment
cp .env.example .env

# 3. Start the dev server
npm run dev
```

App runs at **http://localhost:5173**

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8000` |

> In production (CloudFront), leave `VITE_API_URL` empty — requests go through CloudFront to ALB automatically.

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

---

## Running Tests

```bash
cd frontend
npm run test
```
