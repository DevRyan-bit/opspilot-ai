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

    # Whether anyone can create an account. Unset: yes in development, no in production, where an admin adds users.
    ALLOW_REGISTRATION: bool | None = None

    # Where users open the site. Sign-in providers send users back to PUBLIC_URL/api/v1/auth/oauth/<provider>/callback.
    PUBLIC_URL: str = "http://localhost:5173"
    # A provider is offered once both of its values are set. See docs/social-login.md.
    OAUTH_GOOGLE_CLIENT_ID: str = ""
    OAUTH_GOOGLE_CLIENT_SECRET: str = ""
    OAUTH_GITHUB_CLIENT_ID: str = ""
    OAUTH_GITHUB_CLIENT_SECRET: str = ""
    OAUTH_BITBUCKET_CLIENT_ID: str = ""
    OAUTH_BITBUCKET_CLIENT_SECRET: str = ""
    OAUTH_MICROSOFT_CLIENT_ID: str = ""
    OAUTH_MICROSOFT_CLIENT_SECRET: str = ""
    # "common" accepts Outlook.com and work accounts; use a tenant ID to allow one organisation only.
    OAUTH_MICROSOFT_TENANT: str = "common"

    AI_ENGINE_URL: str = "http://ai-engine:8100"
    AI_ENGINE_TIMEOUT: float = 70.0
    PROMETHEUS_URL: str = "http://prometheus:9090"
    LOKI_URL: str = "http://loki:3100"
    ALERTMANAGER_URL: str = "http://alertmanager:9093"
    GRAFANA_URL: str = "http://grafana:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.BACKEND_CORS_ORIGINS.split(",") if o.strip()]

    @property
    def registration_open(self) -> bool:
        return self.APP_ENV != "production" if self.ALLOW_REGISTRATION is None else self.ALLOW_REGISTRATION

    @model_validator(mode="after")
    def reject_default_secrets(self) -> Self:
        if self.APP_ENV == "production" and (self.SECRET_KEY.startswith("change-me") or len(self.SECRET_KEY) < 32):
            raise ValueError("SECRET_KEY must be a random value of at least 32 characters in production")
        return self


settings = Settings()
