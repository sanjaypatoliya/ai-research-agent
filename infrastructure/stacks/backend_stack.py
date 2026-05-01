import os
import aws_cdk as cdk
from aws_cdk import (
    Stack, Duration,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns,
    aws_ecr_assets as ecr_assets,
    aws_ssm as ssm,
)
from constructs import Construct


class BackendStack(Stack):
    def __init__(self, scope: Construct, id: str, env_name: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        vpc = ec2.Vpc(self, "Vpc", max_azs=2, nat_gateways=1)

        cluster = ecs.Cluster(self, "Cluster", vpc=vpc, cluster_name=f"ai-research-agent-{env_name}")

        anthropic_key = ssm.StringParameter.from_secure_string_parameter_attributes(
            self, "AnthropicKey",
            parameter_name=f"/ai-research-agent/{env_name}/anthropic-api-key",
        )

        tavily_key = ssm.StringParameter.from_secure_string_parameter_attributes(
            self, "TavilyKey",
            parameter_name=f"/ai-research-agent/{env_name}/tavily-api-key",
        )

        image = ecs.ContainerImage.from_asset(
            os.path.join(os.path.dirname(__file__), "../../backend"),
            platform=ecr_assets.Platform.LINUX_AMD64,
        )

        fargate = ecs_patterns.ApplicationLoadBalancedFargateService(
            self, "Service",
            cluster=cluster,
            service_name=f"ai-research-agent-service-{env_name}",
            cpu=512,
            memory_limit_mib=1024,
            desired_count=1,
            task_image_options=ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
                image=image,
                container_port=8000,
                secrets={
                    "ANTHROPIC_API_KEY": ecs.Secret.from_ssm_parameter(anthropic_key),
                    "TAVILY_API_KEY": ecs.Secret.from_ssm_parameter(tavily_key),
                },
            ),
            public_load_balancer=True,
        )

        fargate.load_balancer.set_attribute("idle_timeout.timeout_seconds", "120")
        fargate.target_group.configure_health_check(path="/health")

        self.alb_dns = fargate.load_balancer.load_balancer_dns_name
        cdk.CfnOutput(self, "AlbDns", value=self.alb_dns)
