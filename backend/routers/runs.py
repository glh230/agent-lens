"""
/runs router — log and retrieve agent runs.
"""

import logging
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from database import get_db
from models import AgentRun
from schemas import RunCreate, RunRead, RunList
from auth import verify_api_key

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunRead, status_code=201)
def create_run(
    payload: RunCreate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Log a new agent run. Returns the created record."""
    total = payload.prompt_tokens + payload.completion_tokens
    run = AgentRun(
        agent_name=payload.agent_name,
        provider=payload.provider,
        model=payload.model,
        status=payload.status,
        prompt_tokens=payload.prompt_tokens,
        completion_tokens=payload.completion_tokens,
        total_tokens=total,
        latency_ms=payload.latency_ms,
        cost_usd=payload.cost_usd,
        error_message=payload.error_message,
        prompt_preview=payload.prompt_preview,
        response_preview=payload.response_preview,
        metadata_=payload.metadata or {},
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    logger.info("Logged run %s for agent '%s' (status=%s)", run.id, run.agent_name, run.status)
    return RunRead.from_orm_model(run)


@router.get("", response_model=RunList)
def list_runs(
    agent_name: Optional[str] = Query(None),
    provider: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    since: Optional[datetime] = Query(None, description="ISO datetime lower bound"),
    until: Optional[datetime] = Query(None, description="ISO datetime upper bound"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """List agent runs with optional filters and pagination."""
    q = db.query(AgentRun)
    if agent_name:
        q = q.filter(AgentRun.agent_name == agent_name)
    if provider:
        q = q.filter(AgentRun.provider == provider)
    if status:
        q = q.filter(AgentRun.status == status)
    if since:
        q = q.filter(AgentRun.created_at >= since)
    if until:
        q = q.filter(AgentRun.created_at <= until)

    total = q.count()
    items = (
        q.order_by(desc(AgentRun.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return RunList(
        items=[RunRead.from_orm_model(r) for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{run_id}", response_model=RunRead)
def get_run(
    run_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Retrieve a single run by ID."""
    run = db.query(AgentRun).filter(AgentRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunRead.from_orm_model(run)
