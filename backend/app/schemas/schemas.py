from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["admin", "developer"]
RunStatus = Literal["pending", "running", "success", "failed", "cancelled"]
DeploymentStatus = Literal["pending", "deploying", "success", "failed", "rolled_back"]
Severity = Literal["critical", "high", "medium", "low"]
IncidentStatus = Literal["open", "acknowledged", "resolved"]


# Auth
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None
    type: str | None = None
    role: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)


class RegistrationOut(BaseModel):
    open: bool


class OAuthProviderOut(BaseModel):
    id: str
    name: str


class OAuthStart(BaseModel):
    url: str


# User
class UserBase(BaseModel):
    email: EmailStr
    username: str
    role: str = "developer"
    is_active: bool = True


class UserCreate(RegisterRequest):
    role: Role = "developer"


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = None
    role: Role | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserOut(BaseModel):
    id: UUID
    email: str  # validated on input; the seeded admin has a .local address, which EmailStr rejects
    username: str
    role: str
    is_active: bool
    created_at: datetime
    last_login_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ActivityLogOut(BaseModel):
    id: UUID
    user_id: UUID | None = None
    action: str
    resource_type: str | None = None
    resource_id: str | None = None
    details: dict[str, Any] | None = None
    ip_address: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Application
class ApplicationCreate(BaseModel):
    name: str
    description: str | None = None
    repo_url: str | None = None
    status: str = "active"


class ApplicationUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    repo_url: str | None = None
    status: str | None = None


class ApplicationOut(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    repo_url: str | None = None
    status: str
    owner_id: UUID | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Pipeline
class PipelineCreate(BaseModel):
    application_id: UUID | None = None
    name: str
    provider: str = "github"
    config_ref: str | None = None


class PipelineOut(BaseModel):
    id: UUID
    application_id: UUID | None = None
    name: str
    provider: str
    config_ref: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PipelineRunCreate(BaseModel):
    pipeline_id: UUID | None = None
    application_id: UUID | None = None
    trigger: str = "manual"
    branch: str | None = None
    commit_sha: str | None = None


class PipelineRunOut(BaseModel):
    id: UUID
    pipeline_id: UUID | None = None
    application_id: UUID | None = None
    status: str
    trigger: str
    branch: str | None = None
    commit_sha: str | None = None
    logs: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Deployment
class DeploymentCreate(BaseModel):
    application_id: UUID | None = None
    pipeline_run_id: UUID | None = None
    environment: str = "test"
    image_tag: str | None = None
    version: str | None = None
    strategy: str = "rolling"


class DeploymentOut(BaseModel):
    id: UUID
    application_id: UUID | None = None
    pipeline_run_id: UUID | None = None
    environment: str
    status: str
    image_tag: str | None = None
    version: str | None = None
    strategy: str
    details: dict[str, Any] | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Incident
class IncidentCreate(BaseModel):
    application_id: UUID | None = None
    title: str
    description: str | None = None
    severity: Severity = "medium"
    source: str = "manual"
    category: str | None = None
    logs: str | None = None


class IncidentUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    severity: Severity | None = None
    status: IncidentStatus | None = None
    category: str | None = None
    logs: str | None = None
    ai_summary: str | None = None


class IncidentOut(BaseModel):
    id: UUID
    application_id: UUID | None = None
    title: str
    description: str | None = None
    severity: str
    status: str
    source: str
    category: str | None = None
    logs: str | None = None
    ai_summary: str | None = None
    detected_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Security
class SecurityScanCreate(BaseModel):
    application_id: UUID | None = None
    tool: str
    target: str | None = None


class FindingCounts(BaseModel):
    critical: int = Field(default=0, ge=0)
    high: int = Field(default=0, ge=0)
    medium: int = Field(default=0, ge=0)
    low: int = Field(default=0, ge=0)


class SecurityScanIngest(BaseModel):
    application_id: UUID | None = None
    tool: str = Field(min_length=1, max_length=50)
    target: str | None = Field(default=None, max_length=500)
    status: str = Field(default="completed", max_length=50)
    summary: Any = None
    findings: Any = None
    counts: FindingCounts = FindingCounts()


class SecurityScanOut(BaseModel):
    id: UUID
    application_id: UUID | None = None
    tool: str
    target: str | None = None
    status: str
    summary: dict[str, Any] | None = None
    findings: dict[str, Any] | None = None
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Health
class HealthCheckOut(BaseModel):
    id: UUID
    application_id: UUID | None = None
    name: str
    endpoint: str | None = None
    status: str
    last_checked_at: datetime | None = None
    details: dict[str, Any] | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Alertmanager webhook (payload version 4); fields we do not use are ignored
class Alert(BaseModel):
    status: Literal["firing", "resolved"]
    labels: dict[str, str] = {}
    annotations: dict[str, str] = {}
    fingerprint: str = Field(min_length=1, max_length=100)


class AlertWebhook(BaseModel):
    alerts: list[Alert]


class Message(BaseModel):
    message: str
