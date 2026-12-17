# Infrastructure — AWS CDK (Python)

All AWS infrastructure defined as code using AWS CDK (Python).

<a href="https://www.credly.com/badges/0033135c-d9c8-4e74-9166-fb279d5b8459"><img src="../assets/aws-certified-devops-engineer-professional.png" alt="AWS Certified DevOps Engineer – Professional" width="100" align="left"></a>

**Built by Sanjay Patoliya**<br>
AWS Certified DevOps Engineer – Professional<br>
[View credential](https://www.credly.com/badges/0033135c-d9c8-4e74-9166-fb279d5b8459)

<br clear="left">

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
                    ┌──────────────┼──────────────┐
                    ▼              ▼              ▼
              Tavily API     Wikipedia API    arXiv API
            (via NAT GW)    (via NAT GW)   (via NAT GW)
                    └──────────────┼──────────────┘
                                   ▼
                             Anthropic Claude
                       (via NAT GW → api.anthropic.com)
                         SSM Parameter Store — API keys
                                   │
                                   ▼
                               DynamoDB
                          (conversation history)
```

---

## CDK Stacks

| Stack | Description |
|---|---|
| `AiResearchAgent-Backend-dev` | VPC, ECS Fargate, ALB, DynamoDB table |
| `AiResearchAgent-Frontend-dev` | CloudFront distribution + S3 static site |

### BackendStack
- VPC with 2 AZs and 1 NAT Gateway
- ECS Fargate service (512 CPU, 1024MB memory)
- Application Load Balancer (public)
- ALB idle timeout: 120s (for long agent reasoning chains)
- `ANTHROPIC_API_KEY` and `TAVILY_API_KEY` injected from SSM Parameter Store
- `DYNAMODB_TABLE` env var passed directly to container
- Health check at `/health`
- Docker image built for `linux/amd64` (works on Apple Silicon Macs)
- DynamoDB table with GSI for listing conversations by recency
- ECS task role granted read/write access to DynamoDB table

### FrontendStack
- CloudFront distribution with OAC (Origin Access Control)
- `/api/v1/*` behaviour proxies to ALB (single HTTPS endpoint, no mixed content)
- CloudFront read timeout: 120s (for SSE streaming)
- SPA routing: 404/403 → `index.html`
- `BucketDeployment` auto-uploads `frontend/dist/` to S3 on every `cdk deploy`

---

## Project Structure

```
infrastructure/
├── app.py                     # CDK entry point — wires all stacks
├── cdk.json                   # CDK config (profile: ai-research-agent)
├── requirements.txt           # CDK Python dependencies
├── iam-deploy-policy-1.json   # IAM policy: CloudFormation, S3, ECR, ECS, SSM, DynamoDB
├── iam-deploy-policy-2.json   # IAM policy: EC2/VPC, ALB, CloudFront, IAM roles, CloudWatch
└── stacks/
    ├── backend_stack.py       # ECS Fargate + ALB + VPC + DynamoDB
    └── frontend_stack.py      # CloudFront + S3 static site
```

---

## IAM Permissions

The IAM user used for deployment needs two customer managed policies attached.

**Go to:** AWS Console → IAM → Users → `ai-research-agent` → Add permissions → Attach policies

Attach both files as customer managed policies:

| File | Covers |
|---|---|
| `iam-deploy-policy-1.json` | CloudFormation, S3, ECR, ECS, SSM, DynamoDB |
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

CDK automatically:
- Builds and pushes the Docker image to ECR
- Creates/updates the DynamoDB table
- Uploads `frontend/dist/` to S3 and invalidates CloudFront

### Destroy all stacks

```bash
make destroy

# Or manually
cdk destroy --all --profile ai-research-agent
```

> The DynamoDB table has `removal_policy=RETAIN` — it is NOT deleted on `cdk destroy`. Delete it manually from the AWS Console if needed.

---

## Environment Variables (CDK context)

| Context key | Description | Default |
|---|---|---|
| `env` | Environment name used in stack/resource names | `dev` |
| `account` | AWS account ID | CDK_DEFAULT_ACCOUNT |
| `region` | AWS region | CDK_DEFAULT_REGION or `us-east-1` |

Pass context values at deploy time:
```bash
cdk deploy --all --context env=prod --profile ai-research-agent
```

---

## Author

**Sanjay Patoliya**

AWS Certified DevOps Engineer – Professional · [View credential](https://www.credly.com/badges/0033135c-d9c8-4e74-9166-fb279d5b8459)

- Email: hello@sanjaypatoliya.com
- LinkedIn: https://linkedin.com/in/sanjaykumar-patoliya-b234a287/
- GitHub: https://github.com/sanjaypatoliya
- Portfolio: https://sanjaypatoliya.com
