"""
Tests for /runs endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import app
from database import Base, get_db

# Use in-memory SQLite for tests
TEST_DB_URL = "sqlite:///./test_agent_lens.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

import models
Base.metadata.create_all(bind=test_engine)

client = TestClient(app)

SAMPLE_RUN = {
    "agent_name": "test-agent",
    "provider": "openai",
    "model": "gpt-4o",
    "status": "success",
    "prompt_tokens": 500,
    "completion_tokens": 200,
    "latency_ms": 1200.5,
    "cost_usd": 0.0035,
    "metadata": {"task": "test"},
}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_run():
    r = client.post("/runs", json=SAMPLE_RUN)
    assert r.status_code == 201
    data = r.json()
    assert data["agent_name"] == "test-agent"
    assert data["total_tokens"] == 700
    assert "id" in data


def test_list_runs():
    r = client.get("/runs")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert data["total"] >= 1


def test_filter_by_agent():
    r = client.get("/runs?agent_name=test-agent")
    assert r.status_code == 200
    items = r.json()["items"]
    assert all(item["agent_name"] == "test-agent" for item in items)


def test_get_run_by_id():
    # Create a run first
    create_r = client.post("/runs", json=SAMPLE_RUN)
    run_id = create_r.json()["id"]
    r = client.get(f"/runs/{run_id}")
    assert r.status_code == 200
    assert r.json()["id"] == run_id


def test_run_not_found():
    r = client.get("/runs/nonexistent-id-12345")
    assert r.status_code == 404


def test_invalid_status():
    bad = {**SAMPLE_RUN, "status": "invalid_status"}
    r = client.post("/runs", json=bad)
    assert r.status_code == 422


def test_global_summary():
    r = client.get("/metrics/summary")
    assert r.status_code == 200
    data = r.json()
    assert "total_runs" in data
    assert "total_cost_usd" in data
    assert data["total_runs"] >= 0


def test_agent_summaries():
    r = client.get("/metrics/agents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_timeseries():
    r = client.get("/metrics/timeseries?hours=24&bucket_minutes=60")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert "bucket" in data[0]
        assert "runs" in data[0]


def test_list_agents():
    r = client.get("/agents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def teardown_module(module):
    """Clean up test database."""
    import os
    if os.path.exists("./test_agent_lens.db"):
        os.remove("./test_agent_lens.db")
