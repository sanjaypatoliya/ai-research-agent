import os
import aws_cdk as cdk
from stacks.storage_stack import StorageStack
from stacks.backend_stack import BackendStack
from stacks.frontend_stack import FrontendStack

app = cdk.App()

env_name = app.node.try_get_context("env") or "dev"

aws_env = cdk.Environment(
    account=app.node.try_get_context("account") or os.environ.get("CDK_DEFAULT_ACCOUNT"),
    region=app.node.try_get_context("region") or os.environ.get("CDK_DEFAULT_REGION") or "us-east-1",
)

storage_stack = StorageStack(app, f"AiResearchAgent-Storage-{env_name}", env_name=env_name, env=aws_env)

backend_stack = BackendStack(app, f"AiResearchAgent-Backend-{env_name}", env_name=env_name, env=aws_env)
backend_stack.add_dependency(storage_stack)

frontend_stack = FrontendStack(
    app, f"AiResearchAgent-Frontend-{env_name}",
    env_name=env_name,
    bucket=storage_stack.bucket,
    backend_url=f"http://{backend_stack.alb_dns}",
    env=aws_env,
)
frontend_stack.add_dependency(backend_stack)

app.synth()
