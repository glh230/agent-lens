"""
/metrics router — aggregated analytics for the dashboard.
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from database import get_db
from models import AgentRun
from schemas import AgentSummary, GlobalSummary, TimeseriesPoint
from auth import verify_api_key

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/metrics", tags=["metrics"])


def _utcnow():
    return datetime.now(timezone.utc)


@router.get("/summary", response_model=GlobalSummary)
def global_summary(
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Overall platform metrics: totals, averages, error rate."""
    now = _utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    total_runs = db.query(func.count(AgentRun.id)).scalar() or 0
    total_cost = db.query(func.sum(AgentRun.cost_usd)).scalar() or 0.0
    total_tokens = db.query(func.sum(AgentRun.total_tokens)).scalar() or 0
    avg_latency = db.query(func.avg(AgentRun.latency_ms)).scalar()
    error_count = (
        db.query(func.count(AgentRun.id))
        .filter(AgentRun.status == "error")
        .scalar()
        or 0
    )
    active_agents = (
        db.query(func.count(func.distinct(AgentRun.agent_name))).scalar() or 0
    )
    runs_today = (
        db.query(func.count(AgentRun.id))
        .filter(AgentRun.created_at >= today_start)
        .scalar()
        or 0
    )
    cost_today = (
        db.query(func.sum(AgentRun.cost_usd))
        .filter(AgentRun.created_at >= today_start)
        .scalar()
        or 0.0
    )

    return GlobalSummary(
        total_runs=total_runs,
        total_cost_usd=round(total_cost, 6),
        total_tokens=total_tokens,
        avg_latency_ms=round(avg_latency, 2) if avg_latency else None,
        error_rate=round(error_count / total_runs, 4) if total_runs else 0.0,
        active_agents=active_agents,
        runs_today=runs_today,
        cost_today=round(cost_today, 6),
    )


@router.get("/agents", response_model=List[AgentSummary])
def agent_summaries(
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Per-agent aggregated metrics, sorted by total cost descending."""
    agents = (
        db.query(AgentRun.agent_name)
        .distinct()
        .order_by(AgentRun.agent_name)
        .all()
    )

    summaries = []
    for (name,) in agents:
        runs = db.query(AgentRun).filter(AgentRun.agent_name == name).all()
        if not runs:
            continue
        total = len(runs)
        success = sum(1 for r in runs if r.status == "success")
        errors = sum(1 for r in runs if r.status == "error")
        cost = sum(r.cost_usd or 0 for r in runs)
        tokens = sum(r.total_tokens or 0 for r in runs)
        latencies = [r.latency_ms for r in runs if r.latency_ms is not None]
        avg_lat = sum(latencies) / len(latencies) if latencies else None
        # P95 approximation: sort and take 95th percentile index
        p95_lat = None
        if latencies:
            sorted_lat = sorted(latencies)
            idx = max(0, int(0.95 * len(sorted_lat)) - 1)
            p95_lat = sorted_lat[idx]
        last_run = max((r.created_at for r in runs), default=None)

        summaries.append(
            AgentSummary(
                agent_name=name,
                total_runs=total,
                success_runs=success,
                error_runs=errors,
                error_rate=round(errors / total, 4) if total else 0.0,
                total_cost_usd=round(cost, 6),
                avg_latency_ms=round(avg_lat, 2) if avg_lat else None,
                p95_latency_ms=round(p95_lat, 2) if p95_lat else None,
                total_tokens=tokens,
                last_run=last_run,
            )
        )

    return sorted(summaries, key=lambda s: s.total_cost_usd, reverse=True)


@router.get("/timeseries", response_model=List[TimeseriesPoint])
def timeseries(
    hours: int = Query(24, ge=1, le=168, description="Look-back window in hours"),
    bucket_minutes: int = Query(60, ge=5, le=1440, description="Bucket size in minutes"),
    agent_name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    """Time-bucketed run count, cost, latency, and error rate for charting."""
    now = _utcnow()
    since = now - timedelta(hours=hours)

    q = db.query(AgentRun).filter(AgentRun.created_at >= since)
    if agent_name:
        q = q.filter(AgentRun.agent_name == agent_name)
    runs = q.order_by(AgentRun.created_at).all()

    # Build time buckets
    bucket_delta = timedelta(minutes=bucket_minutes)
    buckets: dict[datetime, list] = {}
    cursor = since
    while cursor <= now:
        buckets[cursor] = []
        cursor += bucket_delta

    for run in runs:
        # Normalize created_at to UTC (SQLite may return naive datetimes)
        run_ts = run.created_at
        if run_ts.tzinfo is None:
            run_ts = run_ts.replace(tzinfo=timezone.utc)
        # Find which bucket this run belongs to
        bucket_idx = int((run_ts - since).total_seconds() / (bucket_minutes * 60))
        bucket_start = since + timedelta(minutes=bucket_idx * bucket_minutes)
        if bucket_start in buckets:
            buckets[bucket_start].append(run)

    points = []
    for bucket_time in sorted(buckets):
        bucket_runs = buckets[bucket_time]
        count = len(bucket_runs)
        if count == 0:
            points.append(
                TimeseriesPoint(
                    bucket=bucket_time,
                    runs=0,
                    cost_usd=0.0,
                    avg_latency_ms=None,
                    error_rate=0.0,
                )
            )
            continue
        cost = sum(r.cost_usd or 0 for r in bucket_runs)
        errors = sum(1 for r in bucket_runs if r.status == "error")
        lats = [r.latency_ms for r in bucket_runs if r.latency_ms is not None]
        avg_lat = sum(lats) / len(lats) if lats else None
        points.append(
            TimeseriesPoint(
                bucket=bucket_time,
                runs=count,
                cost_usd=round(cost, 6),
                avg_latency_ms=round(avg_lat, 2) if avg_lat else None,
                error_rate=round(errors / count, 4),
            )
        )

    return points
