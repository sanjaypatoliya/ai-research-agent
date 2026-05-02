SHELL := /bin/bash
PROFILE ?= ai-research-agent
.PHONY: test-backend test-frontend test build deploy destroy

test-backend:
	@echo "Running backend tests..."
	@cd backend && source .venv/bin/activate && python3 -m pytest --tb=short -q
	@echo "Backend tests passed."

test-frontend:
	@echo "Running frontend tests..."
	@cd frontend && npm run test -- --run
	@echo "Frontend tests passed."

test: test-backend test-frontend

build:
	@echo "Building frontend..."
	@cd frontend && npm run build
	@echo "Frontend build complete."

deploy: test build
	@echo "All tests passed. Deploying..."
	@cd infrastructure && source .venv/bin/activate && JSII_SILENCE_WARNING_DEPRECATED_NODE_VERSION=1 cdk deploy --all
	@BUCKET=$$(aws cloudformation describe-stacks --stack-name AiResearchAgent-Frontend-dev --profile $(PROFILE) --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text); \
	echo "Uploading frontend to s3://$$BUCKET ..."; \
	aws s3 sync frontend/dist/ s3://$$BUCKET --profile $(PROFILE) --delete
	@echo "Deployment complete."

destroy:
	@echo "Destroying all AWS stacks..."
	@cd infrastructure && source .venv/bin/activate && JSII_SILENCE_WARNING_DEPRECATED_NODE_VERSION=1 cdk destroy --all
	@echo "All stacks destroyed."
