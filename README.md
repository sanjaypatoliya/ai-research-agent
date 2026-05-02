# AI Research Agent

Ask any research question — a LangGraph ReAct agent searches the web and Wikipedia in real time, streams its reasoning step-by-step, and delivers a comprehensive answer.

---

## Architecture

```
Browser
  │
  ▼
CloudFront (HTTPS)
  ├── /* ──────────────► S3 (React static files)
  └── /api/v1/* ───────► ALB
                           │
                           ▼
                      ECS Fargate (FastAPI)
                           │
                           ▼
                      LangGraph ReAct Agent
                           │
                  ┌────────┴────────┐
                  ▼                 ▼
            Tavily API         Wikipedia API
          (web search)      (background facts)
                  │
                  ▼
            Anthropic Claude
          (reasoning + answer)
                  │
                  ▼
           SSE Stream → Browser
       (tokens + tool trace events)
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + TypeScript + Vite + TailwindCSS |
| Backend | FastAPI (Python 3.12) |
| AI Agent | LangGraph ReAct + Anthropic Claude (claude-sonnet-4-6) |
| Web Search | Tavily API |
| Knowledge | Wikipedia API |
| Streaming | Server-Sent Events (SSE) |
| Hosting | ECS Fargate + ALB + CloudFront |
| IaC | AWS CDK (Python) |

---

## AWS Services Used

| Service | Purpose |
|---|---|
| Amazon ECS Fargate | Serverless container hosting for FastAPI |
| Application Load Balancer | Routes traffic to ECS tasks |
| Amazon CloudFront | CDN + HTTPS termination |
| Amazon S3 | React static file hosting |
| AWS SSM Parameter Store | Secure API key storage (Anthropic + Tavily) |
| Amazon ECR | Docker image registry |
| Amazon VPC + NAT Gateway | Private network with outbound internet for API calls |
| AWS CDK (Python) | Infrastructure as Code |

---

## Features

- Ask any research question in natural language
- LangGraph ReAct agent decides when to search and what to look for
- Live agent trace panel shows every tool call as it happens
- Token-by-token streaming of the final answer
- Suggestion prompts for quick start
- Keyboard shortcut: Enter to send, Shift+Enter for new line

---

## Project Structure

```
ai-research-agent/
├── backend/          # FastAPI Python backend + LangGraph agent
├── frontend/         # React TypeScript frontend
├── infrastructure/   # AWS CDK Python stacks
└── Makefile          # Deploy and test commands
```

## Sub-READMEs

- [Backend →](backend/README.md) — API endpoints, local setup, testing
- [Frontend →](frontend/README.md) — Components, local setup, testing
- [Infrastructure →](infrastructure/README.md) — AWS architecture, CDK stacks, deploy guide

---

## Quick Start

### Prerequisites

| Tool | Version |
|---|---|
| Python | 3.12+ |
| Node.js | 18+ |
| AWS CLI | v2 |
| AWS CDK CLI | latest (`npm install -g aws-cdk`) |

### Run Locally

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in ANTHROPIC_API_KEY and TAVILY_API_KEY
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

App runs at **http://localhost:5173**

### Deploy to AWS

```bash
make deploy
```

This runs all tests first — deployment stops if any test fails.

---

## Makefile Commands

| Command | Description |
|---|---|
| `make test` | Run backend + frontend tests |
| `make test-backend` | Run backend tests only |
| `make test-frontend` | Run frontend tests only |
| `make build` | Build frontend for production |
| `make deploy` | Test → Build → Deploy to AWS |
| `make destroy` | Destroy all AWS stacks |

---

## License

MIT

## Author

**Sanjay Patoliya**

- Email: sbpatoliya@gmail.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
