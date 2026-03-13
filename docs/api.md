# AgentLens API Reference

Base URL: `http://localhost:8000`
Authentication: `X-Api-Key: <your-key>` header (not required in dev mode)

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Endpoints

### POST /runs
Log a new agent run.

**Request body:**
```json
{
  "agent_name": "research-agent",     // required
  "provider": "openai",               // required: openai | anthropic | gemini | ollama | custom
  "model": "gpt-4o",                  // required
  "status": "success",                // success | error | timeout
  "prompt_tokens": 1250,
  "completion_tokens": 430,
  "latency_ms": 2340.5,
  "cost_usd": 0.0231,
  "error_message": null,
  "prompt_preview": "First 500 chars of prompt...",
  "response_preview": "First 500 chars of response...",
  "metadata": { "task": "web_research" }
}
```

**Response:** `201 Created` — full run object with generated `id` and `created_at`.

---

### GET /runs
List runs with optional filters.

**Query params:**
- `agent_name` — filter by agent
- `provider` — filter by provider
- `status` — filter by status
- `since` — ISO datetime lower bound
- `until` — ISO datetime upper bound
- `page` — page number (default: 1)
- `page_size` — results per page (default: 50, max: 200)

**Response:**
```json
{
  "items": [...],
  "total": 1432,
  "page": 1,
  "page_size": 50
}
```

---

### GET /runs/{id}
Get a single run by ID.

**Response:** Full run object, or `404` if not found.

---

### GET /metrics/summary
Global platform metrics.

**Response:**
```json
{
  "total_runs": 1432,
  "total_cost_usd": 4.2312,
  "total_tokens": 3204500,
  "avg_latency_ms": 1823.4,
  "error_rate": 0.043,
  "active_agents": 5,
  "runs_today": 87,
  "cost_today": 0.3214
}
```

---

### GET /metrics/agents
Per-agent aggregated metrics.

**Response:** Array of agent summary objects, sorted by cost descending.

---

### GET /metrics/timeseries
Time-bucketed metrics for charts.

**Query params:**
- `hours` — look-back window in hours (default: 24, max: 168)
- `bucket_minutes` — bucket size in minutes (default: 60, max: 1440)
- `agent_name` — filter to specific agent (optional)

**Response:** Array of `{ bucket, runs, cost_usd, avg_latency_ms, error_rate }`.

---

### GET /agents
List all known agents with run counts.

---

### GET /agents/{agent_name}/runs
Most recent runs for a specific agent.

**Query params:** `limit` (default: 20, max: 200)

---

### GET /health
Liveness probe. Returns `{ "status": "ok" }`.
