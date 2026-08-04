from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "deep-research-agent"))

from deep_research_agent.app import create_app  # noqa: E402
from deep_research_agent.settings import Settings  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


def main() -> None:
    app = create_app(settings=Settings(demo_mode=True, daily_requests_per_ip=3))
    with TestClient(app) as client:
        health = client.get("/health")
        health.raise_for_status()
        home = client.get("/")
        home.raise_for_status()
        response = client.post(
            "/api/research",
            json={"question": "Why are explicit Agent workflows testable?", "depth": "quick"},
        )
        response.raise_for_status()
        research_id = response.json()["research_id"]
        for _ in range(100):
            job = client.get(f"/api/research/{research_id}").json()
            if job["status"] in {"completed", "failed"}:
                break
            time.sleep(0.01)
    if job["status"] != "completed" or "## Sources" not in job["report"]["markdown"]:
        raise SystemExit(f"Smoke failed: {job}")
    print("Demo HTTP smoke: PASS")


if __name__ == "__main__":
    main()
