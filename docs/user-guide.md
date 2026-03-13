# AgentLens User Guide

## What is AgentLens?

AgentLens is an observability platform for AI agents. Just as DataDog monitors your web servers, AgentLens monitors your AI agents — tracking every LLM call's cost, latency, and success/failure status.

## Getting Started

### 1. Start the platform

```bash
cp .env.example .env
docker-compose up --build
```

- Dashboard: http://localhost:3000
- API: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs

### 2. Load demo data

```bash
cd backend
pip install -r requirements.txt
python seed.py
```

This loads 200 realistic sample runs across 5 agents and 4 providers.

### 3. Log your first real run

```bash
curl -X POST http://localhost:8000/runs \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "my-agent",
    "provider": "openai",
    "model": "gpt-4o-mini",
    "prompt_tokens": 500,
    "completion_tokens": 200,
    "latency_ms": 1450,
    "cost_usd": 0.000105,
    "status": "success"
  }'
```

## Dashboard Tour

### Overview page (`/`)
- **Stat cards** — total runs, cost, average latency, error rate
- **Area charts** — 24h trends for runs, cost, and latency
- **Agents table** — per-agent breakdown with P95 latency
- **Recent runs** — live feed of the last 20 runs

### Runs page (`/runs`)
Full paginated list of all runs. Filterable by agent, status.

### Agents page (`/agents`)
Card view of all agents with full metric breakdown.

## Integrating with Your Agent

### Option A: Direct REST API
Send a POST request after each LLM call:

```python
import httpx, time

def call_llm_with_tracking(prompt: str) -> str:
    start = time.time()
    response = openai_client.chat.completions.create(...)
    latency_ms = (time.time() - start) * 1000
    
    # Log to AgentLens
    httpx.post("http://localhost:8000/runs", json={
        "agent_name": "my-pipeline",
        "provider": "openai",
        "model": "gpt-4o",
        "prompt_tokens": response.usage.prompt_tokens,
        "completion_tokens": response.usage.completion_tokens,
        "latency_ms": latency_ms,
        "cost_usd": calculate_cost(response.usage),
        "status": "success",
    })
    return response.choices[0].message.content
```

### Option B: Context manager (Python SDK)
See `backend/sdk_example.py` for a full example wrapper.

## Production Deployment

1. Set a strong `API_KEY` in `.env`
2. Replace SQLite with PostgreSQL: `DATABASE_URL=postgresql://...`
3. Put HTTPS in front (nginx / Caddy / cloud LB)
4. Set `CORS_ORIGINS` to your actual frontend domain

## FAQ

**Q: Does AgentLens send my prompts to any external service?**
A: No. Everything runs locally. Prompt/response previews are stored only in your database.

**Q: Can I use this with Ollama / local models?**
A: Yes! Set `provider: "ollama"` and `cost_usd: 0` (local inference is free).

**Q: How do I reset the database?**
A: Delete `backend/agent_lens.db` and restart the backend.
