"""
Seed script: populate the DB with realistic sample data for demo/dev.
Run: python seed.py
"""

import random
import sys
from datetime import datetime, timezone, timedelta

sys.path.insert(0, ".")
from database import SessionLocal, create_tables
from models import AgentRun

AGENTS = ["research-agent", "code-reviewer", "email-drafter", "data-extractor", "summarizer"]
PROVIDERS = ["openai", "anthropic", "gemini", "ollama"]
MODELS = {
    "openai": ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"],
    "anthropic": ["claude-3-5-sonnet", "claude-3-haiku"],
    "gemini": ["gemini-2.5-flash", "gemini-2.0-pro"],
    "ollama": ["llama3.3", "mistral-nemo"],
}
COST_PER_1K = {
    "gpt-4o": 0.005, "gpt-4o-mini": 0.00015, "gpt-3.5-turbo": 0.0005,
    "claude-3-5-sonnet": 0.003, "claude-3-haiku": 0.00025,
    "gemini-2.5-flash": 0.00075, "gemini-2.0-pro": 0.002,
    "llama3.3": 0.0, "mistral-nemo": 0.0,
}


def main():
    create_tables()
    db = SessionLocal()
    now = datetime.now(timezone.utc)

    runs = []
    for i in range(200):
        agent = random.choice(AGENTS)
        provider = random.choice(PROVIDERS)
        model = random.choice(MODELS[provider])
        prompt_tok = random.randint(200, 3000)
        comp_tok = random.randint(50, 800)
        latency = random.gauss(1800, 600)
        latency = max(200, latency)
        status = random.choices(["success", "error", "timeout"], weights=[88, 9, 3])[0]
        cost = (prompt_tok + comp_tok) / 1000 * COST_PER_1K.get(model, 0.001)
        offset = timedelta(hours=random.uniform(0, 72))
        created_at = now - offset

        run = AgentRun(
            agent_name=agent,
            provider=provider,
            model=model,
            status=status,
            prompt_tokens=prompt_tok,
            completion_tokens=comp_tok,
            total_tokens=prompt_tok + comp_tok,
            latency_ms=round(latency, 1),
            cost_usd=round(cost, 6),
            error_message="Rate limit exceeded" if status == "error" else None,
            prompt_preview="Analyze the following document and extract key insights...",
            response_preview="Based on my analysis, here are the key findings..." if status == "success" else None,
            metadata_={"task": f"task_{random.randint(1, 20)}", "session": f"sess_{i}"},
            created_at=created_at,
        )
        runs.append(run)

    db.bulk_save_objects(runs)
    db.commit()
    db.close()
    print(f"✅ Seeded {len(runs)} agent runs.")


if __name__ == "__main__":
    main()
