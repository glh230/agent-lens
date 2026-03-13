"""
/agents router — list known agents and per-agent details.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from database import get_db
from models import AgentRun
from auth import verify_api_key

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
def list_agents(
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Return distinct agent names with their run counts."""
    rows = (
        db.query(AgentRun.agent_name, func.count(AgentRun.id).label("runs"))
        .group_by(AgentRun.agent_name)
        .order_by(desc("runs"))
        .all()
    )
    return [{"agent_name": name, "total_runs": count} for name, count in rows]


@router.get("/{agent_name}/runs")
def agent_runs(
    agent_name: str,
    limit: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Most recent N runs for a specific agent."""
    runs = (
        db.query(AgentRun)
        .filter(AgentRun.agent_name == agent_name)
        .order_by(desc(AgentRun.created_at))
        .limit(limit)
        .all()
    )
    if not runs:
        raise HTTPException(status_code=404, detail=f"No runs found for agent '{agent_name}'")
    return [
        {
            "id": r.id,
            "model": r.model,
            "provider": r.provider,
            "status": r.status,
            "cost_usd": r.cost_usd,
            "latency_ms": r.latency_ms,
            "total_tokens": r.total_tokens,
            "created_at": r.created_at,
        }
        for r in runs
    ]
