from __future__ import annotations

from deep_research_agent.app import create_app
from deep_research_agent.models import Evidence, ResearchPlan
from deep_research_agent.providers import FakeLLMProvider, FakeSearchProvider
from deep_research_agent.settings import Settings
from deep_research_agent.workflow import ResearchWorkflow
from fastapi.testclient import TestClient


def make_client() -> TestClient:
    workflow = ResearchWorkflow(
        llm=FakeLLMProvider(plan=ResearchPlan(queries=["agent testing"])),
        search=FakeSearchProvider(
            {
                "agent testing": [
                    Evidence(
                        title="Testing Agents",
                        url="https://example.com/testing",
                        content="Use deterministic provider fakes.",
                        query="agent testing",
                    )
                ]
            }
        ),
    )
    settings = Settings(daily_requests_per_ip=3, job_ttl_seconds=1800)
    return TestClient(create_app(workflow=workflow, settings=settings))


def test_health_endpoint() -> None:
    with make_client() as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_submit_and_poll_research_job() -> None:
    with make_client() as client:
        submitted = client.post(
            "/api/research", json={"question": "How should agents be tested?", "depth": "quick"}
        )
        assert submitted.status_code == 202
        research_id = submitted.json()["research_id"]

        for _ in range(20):
            status = client.get(f"/api/research/{research_id}")
            if status.json()["status"] in {"completed", "failed"}:
                break

    assert status.status_code == 200
    assert status.json()["status"] == "completed"
    assert "Testing Agents" in status.json()["report"]["markdown"]


def test_rate_limit_is_enforced() -> None:
    with make_client() as client:
        for index in range(3):
            response = client.post(
                "/api/research",
                json={"question": f"A sufficiently long question {index}", "depth": "quick"},
            )
            assert response.status_code == 202

        blocked = client.post(
            "/api/research",
            json={"question": "A fourth sufficiently long question", "depth": "quick"},
        )

    assert blocked.status_code == 429


def test_events_endpoint_is_sse() -> None:
    with make_client() as client:
        submitted = client.post(
            "/api/research", json={"question": "Explain agent testing", "depth": "quick"}
        )
        research_id = submitted.json()["research_id"]
        with client.stream("GET", f"/api/research/{research_id}/events") as response:
            payload = "".join(response.iter_text())

    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: progress" in payload
    assert "event: completed" in payload
