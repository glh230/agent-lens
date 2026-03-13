# 🔭 AgentLens

> **Observability & monitoring for AI agents.** Track runs, costs, latency, and errors across every LLM provider in one unified dashboard.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)

---

## Why AgentLens?

As agentic AI systems multiply, teams lose visibility into what their agents are actually doing — how much they cost, where they fail, and how fast they run. AgentLens brings OpenTelemetry-inspired observability to AI agents with a dead-simple SDK and a beautiful real-time dashboard.

**Key features:**
- 📊 **Real-time dashboard** — live agent run feed, cost tracking, latency histograms
- 🤖 **Multi-provider** — OpenAI, Anthropic, Gemini, Ollama, or any custom provider
- 💸 **Cost analytics** — per-agent, per-model, per-day cost breakdowns
- 🚨 **Alerting** — threshold alerts for cost spikes, error rates, and latency
- 🔍 **Trace viewer** — drill into individual runs: full prompt/response, token counts, timing
- 🔑 **API-first** — log runs via REST or Python/JS SDK; export to CSV
- 🐳 **Docker-ready** — one `docker-compose up` to run everything

---

## Quick Start

### Using Docker (recommended)

```bash
git clone https://github.com/YOUR_ORG/agent-lens.git
cd agent-lens
cp .env.example .env
docker-compose up --build
```

Open [http://localhost:3000](http://localhost:3000) — dashboard is live.

### Local development

**Backend (FastAPI):**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn main:app --reload --port 8000
```

**Frontend (Next.js):**
```bash
cd frontend
npm install
cp ../.env.example .env.local
npm run dev
```

---

## Logging an Agent Run

### Via REST API

```bash
curl -X POST http://localhost:8000/runs \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "agent_name": "research-agent",
    "provider": "openai",
    "model": "gpt-4o",
    "prompt_tokens": 1250,
    "completion_tokens": 430,
    "latency_ms": 2340,
    "cost_usd": 0.0231,
    "status": "success",
    "metadata": {"task": "web_research", "query": "latest AI news"}
  }'
```

### Via Python SDK

```python
from agent_lens_sdk import AgentLensClient

client = AgentLensClient(api_key="your-api-key", base_url="http://localhost:8000")

with client.trace("research-agent", model="gpt-4o", provider="openai") as run:
    # your agent code here
    result = call_llm(prompt)
    run.set_metadata({"task": "web_research"})
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  AgentLens Platform                  │
│                                                      │
│  ┌──────────────┐    ┌──────────────────────────┐   │
│  │  Next.js 14  │    │      FastAPI Backend       │   │
│  │  Dashboard   │◄──►│  /runs  /agents  /metrics │   │
│  │  (port 3000) │    │     (port 8000)            │   │
│  └──────────────┘    └────────────┬─────────────┘   │
│                                   │                  │
│                       ┌───────────▼──────────┐      │
│                       │   SQLite Database     │      │
│                       │  (agent_lens.db)      │      │
│                       └──────────────────────┘      │
└─────────────────────────────────────────────────────┘
         ▲
         │  REST API / Python SDK / JS SDK
         │
┌────────┴──────────┐
│  Your AI Agents   │
│ (any provider)    │
└───────────────────┘
```

---

## API Reference

See [`docs/api.md`](docs/api.md) for full OpenAPI documentation.

| Endpoint | Method | Description |
|---|---|---|
| `/runs` | POST | Log a new agent run |
| `/runs` | GET | List runs (filterable) |
| `/runs/{id}` | GET | Get run details |
| `/agents` | GET | List all agents |
| `/agents/{name}/metrics` | GET | Per-agent aggregated metrics |
| `/metrics/summary` | GET | Global cost/latency/error summary |
| `/metrics/timeseries` | GET | Time-bucketed metrics for charts |
| `/health` | GET | Health check |

---

## Configuration

Copy `.env.example` to `.env` and edit:

```env
# Backend
DATABASE_URL=sqlite:///./agent_lens.db
API_KEY=change-me-in-production
SECRET_KEY=change-me-in-production
CORS_ORIGINS=http://localhost:3000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_API_KEY=change-me-in-production
```

---

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## Known Limitations

- SQLite is used for simplicity; swap `DATABASE_URL` for PostgreSQL in production
- No built-in alerting email delivery (alerts are stored; webhook support is planned)
- Frontend build requires Node.js 18+

---

## License

MIT © 2026 — See [LICENSE](LICENSE)

## Version

`v0.1.0` — Initial release, 2026-03-13
