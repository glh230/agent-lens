"""
Pydantic schemas for request/response validation.
"""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


# ─── Agent Run ──────────────────────────────────────────────────────────────

class RunCreate(BaseModel):
    agent_name: str = Field(..., min_length=1, max_length=255)
    provider: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=200)
    status: str = Field(default="success", pattern="^(success|error|timeout)$")
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    latency_ms: Optional[float] = Field(default=None, ge=0)
    cost_usd: float = Field(default=0.0, ge=0)
    error_message: Optional[str] = Field(default=None, max_length=2000)
    prompt_preview: Optional[str] = Field(default=None, max_length=500)
    response_preview: Optional[str] = Field(default=None, max_length=500)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

    @field_validator("agent_name", "provider", "model")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip()


class RunRead(BaseModel):
    id: str
    agent_name: str
    provider: str
    model: str
    status: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: Optional[float]
    cost_usd: float
    error_message: Optional[str]
    prompt_preview: Optional[str]
    response_preview: Optional[str]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_model(cls, obj) -> "RunRead":
        return cls(
            id=obj.id,
            agent_name=obj.agent_name,
            provider=obj.provider,
            model=obj.model,
            status=obj.status,
            prompt_tokens=obj.prompt_tokens,
            completion_tokens=obj.completion_tokens,
            total_tokens=obj.total_tokens,
            latency_ms=obj.latency_ms,
            cost_usd=obj.cost_usd,
            error_message=obj.error_message,
            prompt_preview=obj.prompt_preview,
            response_preview=obj.response_preview,
            metadata=obj.metadata_,
            created_at=obj.created_at,
        )


class RunList(BaseModel):
    items: List[RunRead]
    total: int
    page: int
    page_size: int


# ─── Metrics ─────────────────────────────────────────────────────────────────

class AgentSummary(BaseModel):
    agent_name: str
    total_runs: int
    success_runs: int
    error_runs: int
    error_rate: float
    total_cost_usd: float
    avg_latency_ms: Optional[float]
    p95_latency_ms: Optional[float]
    total_tokens: int
    last_run: Optional[datetime]


class GlobalSummary(BaseModel):
    total_runs: int
    total_cost_usd: float
    total_tokens: int
    avg_latency_ms: Optional[float]
    error_rate: float
    active_agents: int
    runs_today: int
    cost_today: float


class TimeseriesPoint(BaseModel):
    bucket: datetime
    runs: int
    cost_usd: float
    avg_latency_ms: Optional[float]
    error_rate: float


# ─── Alerts ──────────────────────────────────────────────────────────────────

class AlertCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    metric: str = Field(..., pattern="^(cost_usd|latency_ms|error_rate)$")
    operator: str = Field(..., pattern="^(gt|lt|gte|lte)$")
    threshold: float
    window_minutes: int = Field(default=60, ge=1, le=1440)
    agent_name: Optional[str] = None
    enabled: bool = True


class AlertRead(BaseModel):
    id: str
    name: str
    metric: str
    operator: str
    threshold: float
    window_minutes: int
    agent_name: Optional[str]
    enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertEventRead(BaseModel):
    id: str
    alert_id: str
    alert_name: str
    metric: str
    value: float
    threshold: float
    agent_name: Optional[str]
    fired_at: datetime
    acknowledged: bool

    model_config = {"from_attributes": True}
