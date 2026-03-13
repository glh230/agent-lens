"""
SQLAlchemy ORM models for AgentLens.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    DateTime,
    Text,
    JSON,
    Index,
)
from database import Base


def utcnow():
    return datetime.now(timezone.utc)


class AgentRun(Base):
    """
    Records a single LLM / agent invocation.
    Logged via POST /runs from user agents or SDK.
    """

    __tablename__ = "agent_runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_name = Column(String(255), nullable=False, index=True)
    provider = Column(String(100), nullable=False, index=True)  # openai, anthropic, etc.
    model = Column(String(200), nullable=False)
    status = Column(String(50), nullable=False, default="success")  # success | error | timeout
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    latency_ms = Column(Float, nullable=True)
    cost_usd = Column(Float, default=0.0)
    error_message = Column(Text, nullable=True)
    prompt_preview = Column(Text, nullable=True)   # first 500 chars of prompt
    response_preview = Column(Text, nullable=True) # first 500 chars of response
    metadata_ = Column("metadata", JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)

    __table_args__ = (
        Index("ix_agent_runs_agent_created", "agent_name", "created_at"),
        Index("ix_agent_runs_provider_created", "provider", "created_at"),
    )


class Alert(Base):
    """
    Threshold-based alert definitions.
    Alerts are evaluated on each POST /runs.
    """

    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, unique=True)
    metric = Column(String(100), nullable=False)   # cost_usd | latency_ms | error_rate
    operator = Column(String(10), nullable=False)  # gt | lt | gte | lte
    threshold = Column(Float, nullable=False)
    window_minutes = Column(Integer, default=60)   # rolling window for evaluation
    agent_name = Column(String(255), nullable=True)  # None = apply to all agents
    enabled = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AlertEvent(Base):
    """Fired when an alert condition is met."""

    __tablename__ = "alert_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    alert_id = Column(String(36), nullable=False, index=True)
    alert_name = Column(String(255), nullable=False)
    metric = Column(String(100), nullable=False)
    value = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    agent_name = Column(String(255), nullable=True)
    fired_at = Column(DateTime(timezone=True), default=utcnow, index=True)
    acknowledged = Column(Integer, default=0)
