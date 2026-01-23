from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    PROJECT_NAME: str = "Clickbank Support Automation"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "info"

    # ClickBank Settings
    # CLICKBANK_API_KEY: str = "dev_key"
    CLICKBANK_API_KEY: str = Field(..., env="CLICKBANK_API_KEY")
    CLICKBANK_BASE_URL: str = "https://api.clickbank.com/rest/1.3"

    # OpenAI Settings
    OPENAI_API_KEY: str = Field(..., env="OPENAI_API_KEY")
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    # Chatwoot Settings
    CHATWOOT_API_KEY: str = Field(..., env="CHATWOOT_API_KEY")
    CHATWOOT_BASE_URL: str = "https://app.chatwoot.com"
    CHATWOOT_ACCOUNT_ID: str = Field(..., env="CHATWOOT_ACCOUNT_ID")
    CHATWOOT_INBOX_ID: str = Field("1", env="CHATWOOT_INBOX_ID") # New: Needed for creating conversations
    CHATWOOT_ENABLED: bool = Field(False, env="CHATWOOT_ENABLED")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

settings = Settings()
