from datetime import datetime
from typing import Optional, Any
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# Auth
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    type: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)


# User
class UserBase(BaseModel):
    email: EmailStr
    username: str
    role: str = "developer"
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None


class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    username: str
    role: str
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ActivityLogOut(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    action: str
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    details: Optional[dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Application
class ApplicationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    repo_url: Optional[str] = None
    status: str = "active"


class ApplicationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    repo_url: Optional[str] = None
    status: Optional[str] = None


class ApplicationOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    repo_url: Optional[str] = None
    status: str
    owner_id: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Pipeline
class PipelineCreate(BaseModel):
    application_id: Optional[UUID] = None
    name: str
    provider: str = "github"
    config_ref: Optional[str] = None


class PipelineOut(BaseModel):
    id: UUID
    application_id: Optional[UUID] = None
    name: str
    provider: str
    config_ref: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PipelineRunCreate(BaseModel):
    pipeline_id: Optional[UUID] = None
    application_id: Optional[UUID] = None
    trigger: str = "manual"
    branch: Optional[str] = None
    commit_sha: Optional[str] = None


class PipelineRunOut(BaseModel):
    id: UUID
    pipeline_id: Optional[UUID] = None
    application_id: Optional[UUID] = None
    status: str
    trigger: str
    branch: Optional[str] = None
    commit_sha: Optional[str] = None
    logs: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Deployment
class DeploymentCreate(BaseModel):
    application_id: Optional[UUID] = None
    pipeline_run_id: Optional[UUID] = None
    environment: str = "test"
    image_tag: Optional[str] = None
    version: Optional[str] = None
    strategy: str = "rolling"


class DeploymentOut(BaseModel):
    id: UUID
    application_id: Optional[UUID] = None
    pipeline_run_id: Optional[UUID] = None
    environment: str
    status: str
    image_tag: Optional[str] = None
    version: Optional[str] = None
    strategy: str
    details: Optional[dict[str, Any]] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Incident
class IncidentCreate(BaseModel):
    application_id: Optional[UUID] = None
    title: str
    description: Optional[str] = None
    severity: str = "medium"
    source: str = "manual"
    category: Optional[str] = None
    logs: Optional[str] = None


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    category: Optional[str] = None
    logs: Optional[str] = None
    ai_summary: Optional[str] = None


class IncidentOut(BaseModel):
    id: UUID
    application_id: Optional[UUID] = None
    title: str
    description: Optional[str] = None
    severity: str
    status: str
    source: str
    category: Optional[str] = None
    logs: Optional[str] = None
    ai_summary: Optional[str] = None
    detected_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Security
class SecurityScanCreate(BaseModel):
    application_id: Optional[UUID] = None
    tool: str
    target: Optional[str] = None


class SecurityScanOut(BaseModel):
    id: UUID
    application_id: Optional[UUID] = None
    tool: str
    target: Optional[str] = None
    status: str
    summary: Optional[dict[str, Any]] = None
    findings: Optional[dict[str, Any]] = None
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Health
class HealthCheckOut(BaseModel):
    id: UUID
    application_id: Optional[UUID] = None
    name: str
    endpoint: Optional[str] = None
    status: str
    last_checked_at: Optional[datetime] = None
    details: Optional[dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Message(BaseModel):
    message: str
