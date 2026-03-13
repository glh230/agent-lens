"""
AgentLens — FastAPI backend entry point.

Start: uvicorn main:app --reload --port 8000
Docs:  http://localhost:8000/docs
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_tables
from routers import runs, metrics, agents

# ─── Logging ─────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("agent_lens")

# ─── CORS ─────────────────────────────────────────────────────────────────────

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# ─── App lifecycle ────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup."""
    logger.info("Starting AgentLens backend — creating tables...")
    create_tables()
    logger.info("Database ready.")
    yield
    logger.info("AgentLens backend shutting down.")


# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AgentLens API",
    description="Observability & monitoring for AI agents. Track runs, costs, latency, and errors.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────

app.include_router(runs.router)
app.include_router(metrics.router)
app.include_router(agents.router)


# ─── Health check ────────────────────────────────────────────────────────────

@app.get("/health", tags=["system"])
def health():
    """Liveness probe endpoint."""
    return {"status": "ok", "service": "agent-lens", "version": "0.1.0"}


@app.get("/", tags=["system"])
def root():
    return {
        "message": "AgentLens API",
        "docs": "/docs",
        "health": "/health",
    }
