from typing import Self

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "OpsPilot AI"
    APP_ENV: str = "development"
    APP_DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "opspilot"
    POSTGRES_USER: str = "opspilot"
    POSTGRES_PASSWORD: str = "change-me-postgres-password"
    DATABASE_URL: str = "postgresql+psycopg://opspilot:change-me-postgres-password@postgres:5432/opspilot"

    REDIS_URL: str = "redis://redis:6379/0"

    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Shared secret Alertmanager sends to /alerts/webhook. Empty disables the endpoint.
    ALERT_WEBHOOK_TOKEN: str = ""
    LOGIN_MAX_FAILURES: int = 10
    LOGIN_WINDOW_SECONDS: int = 300

    AI_ENGINE_URL: str = "http://ai-engine:8100"
    AI_ENGINE_TIMEOUT: float = 70.0
    PROMETHEUS_URL: str = "http://prometheus:9090"
    LOKI_URL: str = "http://loki:3100"
    ALERTMANAGER_URL: str = "http://alertmanager:9093"
    GRAFANA_URL: str = "http://grafana:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.BACKEND_CORS_ORIGINS.split(",") if o.strip()]

    @model_validator(mode="after")
    def reject_default_secrets(self) -> Self:
        if self.APP_ENV == "production" and (self.SECRET_KEY.startswith("change-me") or len(self.SECRET_KEY) < 32):
            raise ValueError("SECRET_KEY must be a random value of at least 32 characters in production")
        return self


settings = Settings()
