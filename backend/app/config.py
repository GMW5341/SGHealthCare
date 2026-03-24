from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://sgadmin:sgpass123@localhost:5432/sghealthcare"
    redis_url: str = "redis://localhost:6379/0"
    dart_api_key: str = ""
    anthropic_api_key: str = ""
    sg_corp_code: str = "01652539"
    sg_stock_code: str = "398120"

    # LLM cost control
    llm_monthly_cap: int = 500
    guardrail_cache_ttl: int = 86400  # 24 hours

    # DART polling
    dart_poll_interval_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
