from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    tavily_api_key: str = ""
    model_name: str = "claude-sonnet-4-6"
    dynamodb_table: str = "ai-research-agent-conversations"
    aws_region: str = "us-east-1"
    aws_profile: str | None = None


settings = Settings()
