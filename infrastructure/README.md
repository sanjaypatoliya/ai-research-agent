# Infrastructure — AWS CDK (Python)

All AWS infrastructure defined as code using AWS CDK (Python).

---

## Architecture

```
CloudFront Distribution
  ├── Default behaviour  ──► S3 Bucket (React static files)
  └── /api/v1/*          ──► Application Load Balancer
                                   │
                              ECS Fargate (FastAPI)
                              Private Subnet + NAT Gateway
                                   │
                         ┌─────────┴─────────┐
                         ▼                   ▼
                   Tavily API           Wikipedia API
                 (via NAT GW)         (via NAT GW)
                         │
                         ▼
                   Anthropic Claude
                 (via NAT GW → api.anthropic.com)
                   SSM Parameter Store — API keys
```

---

## CDK Stacks

| Stack | Description |
|---|---|
| `AiResearchAgent-Storage-dev` | S3 bucket for React static files |
| `AiResearchAgent-Backend-dev` | VPC, ECS Fargate, ALB |
| `AiResearchAgent-Frontend-dev` | CloudFront distribution + S3 static site |

### StorageStack
- S3 bucket (private, block all public access)
- Removal policy: DESTROY (dev environment)

### BackendStack
- VPC with 2 AZs and 1 NAT Gateway
- ECS Fargate service (512 CPU, 1024MB memory)
- Application Load Balancer (public)
- ALB idle timeout: 120s (for long agent reasoning chains)
- Task IAM role with least-privilege permissions
- `ANTHROPIC_API_KEY` and `TAVILY_API_KEY` injected from SSM Parameter Store
- Health check at `/health`
- Docker image built for `linux/amd64` (works on Apple Silicon Macs)

### FrontendStack
- CloudFront distribution with OAC (Origin Access Control)
- `/api/v1/*` behaviour proxies to ALB (single HTTPS endpoint, no mixed content)
- CloudFront read timeout: 120s (for SSE streaming)
- SPA routing: 404/403 → `index.html`

---

## Project Structure

```
infrastructure/
├── app.py                 # CDK entry point — wires all stacks
├── cdk.json               # CDK config
├── requirements.txt       # CDK Python dependencies
└── stacks/
    ├── storage_stack.py   # S3 bucket
    ├── backend_stack.py   # ECS Fargate + ALB + VPC
    └── frontend_stack.py  # CloudFront + S3 static site
```

---

## IAM Permissions

The IAM user used for deployment needs two inline policies attached.

**Go to:** AWS Console → IAM → Users → `ai-research-agent` → Add permissions → Create inline policy → JSON

Attach both files:

| File | Covers |
|---|---|
| `iam-deploy-policy-1.json` | CloudFormation, S3, ECR, ECS, SSM |
| `iam-deploy-policy-2.json` | EC2/VPC, ALB, CloudFront, IAM roles, CloudWatch Logs |

---

## Local Setup

**Step 1 — Create virtual environment:**
```bash
cd infrastructure
python3 -m venv .venv
source .venv/bin/activate
```

**Step 2 — Install CDK dependencies:**
```bash
pip install -r requirements.txt
```

**Step 3 — Store API keys in SSM Parameter Store:**
```bash
aws ssm put-parameter \
  --name /ai-research-agent/dev/anthropic-api-key \
  --value "your-anthropic-api-key" \
  --type SecureString \
  --profile ai-research-agent

aws ssm put-parameter \
  --name /ai-research-agent/dev/tavily-api-key \
  --value "your-tavily-api-key" \
  --type SecureString \
  --profile ai-research-agent
```

---

## Deploy

```bash
# From repo root
make deploy

# Or manually from infrastructure/
cd infrastructure
source .venv/bin/activate
cdk deploy --all --profile ai-research-agent
```

### Destroy all stacks

```bash
make destroy

# Or manually
cdk destroy --all --profile ai-research-agent
```

---

## Environment Variables (CDK context)

| Context key | Description | Default |
|---|---|---|
| `env` | Environment name used in stack names | `dev` |
| `account` | AWS account ID | CDK_DEFAULT_ACCOUNT |
| `region` | AWS region | CDK_DEFAULT_REGION or `us-east-1` |

Pass context values at deploy time:
```bash
cdk deploy --all --context env=prod --profile ai-research-agent
```

---

## Author

**Sanjay Patoliya**

- Email: sbpatoliya@gmail.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
