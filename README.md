# AI Research Agent

Ask any research question — a LangGraph ReAct agent searches the web, Wikipedia, and arXiv in real time, streams its reasoning step-by-step, delivers a structured research report, and saves every conversation to DynamoDB so you can pick up where you left off.

<a href="https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f"><img src="assets/aws-certified-genai-developer-professional.png" alt="AWS Certified Generative AI Developer – Professional" width="100" align="left"></a>

**Built by Sanjay Patoliya**<br>
AWS Certified Generative AI Developer – Professional<br>
[View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

<br clear="left">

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
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        Tavily API    Wikipedia API  arXiv API
      (web search)   (background    (academic
                       facts)        papers)
              └────────────┼────────────┘
                           ▼
                     Anthropic Claude
                   (reasoning + answer)
                           │
                           ▼
                   SSE Stream → Browser
               (tokens + tool trace events)
                           │
                           ▼
                       DynamoDB
                  (conversation history)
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
| Academic Research | arXiv API |
| Persistence | Amazon DynamoDB |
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
| Amazon DynamoDB | Conversation history persistence |
| AWS SSM Parameter Store | Secure API key storage (Anthropic + Tavily) |
| Amazon ECR | Docker image registry |
| Amazon VPC + NAT Gateway | Private network with outbound internet for API calls |
| AWS CDK (Python) | Infrastructure as Code |

---

## Features

- Ask any research question in natural language
- LangGraph ReAct agent decides when to search and what to look for
- Searches the web (Tavily), Wikipedia, and arXiv academic papers
- Delivers a structured report: Summary, Key Findings, Academic Research, Sources, Conclusion
- Multi-turn conversations — agent remembers full context so follow-up questions build on previous answers
- Live agent trace panel shows every tool call as it happens
- Token-by-token streaming of the final answer
- Conversation history sidebar — browse, load, and delete past conversations
- Suggestion prompts for quick start
- Keyboard shortcut: Enter to send, Shift+Enter for new line
- Resilient agent runs — a failed Wikipedia or arXiv search doesn't stop the research
- Loop protection — each request is capped at 25 agent steps to limit runaway model calls
- Clear error messages in the chat, with error details kept in the server logs

---

## Known Limitations

- **Citations are not verified** — nothing checks that the claims or sources in a report match what the search tools returned. Confirm important facts against the original source.
- **No dedicated prompt injection defence** — text from web pages, Wikipedia and arXiv is passed to the model unfiltered, so malicious content could influence a report.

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
cp .env.example .env   # fill in ANTHROPIC_API_KEY, TAVILY_API_KEY, DYNAMODB_TABLE, AWS_PROFILE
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

AWS Certified Generative AI Developer – Professional · [View credential](https://www.credly.com/badges/07b72ea4-3385-4c09-9f64-a165cfe8000f)

- Email: hello@sanjaypatoliya.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
