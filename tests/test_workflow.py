from __future__ import annotations

import pytest
from deep_research_agent.models import Depth, Evidence, ResearchPlan, ResearchRequest
from deep_research_agent.providers import FakeLLMProvider, FakeSearchProvider
from deep_research_agent.workflow import ResearchWorkflow


@pytest.mark.asyncio
async def test_workflow_deduplicates_sources_and_emits_cited_report() -> None:
    llm = FakeLLMProvider(plan=ResearchPlan(queries=["agent loop", "agent loop testing"]))
    duplicate = Evidence(
        title="Agent Guide",
        url="https://example.com/guide?utm_source=test",
        content="Agents combine a model, tools, a loop, and feedback.",
        query="agent loop",
    )
    search = FakeSearchProvider(
        {
            "agent loop": [duplicate],
            "agent loop testing": [
                duplicate.model_copy(update={"url": "https://example.com/guide"}),
                Evidence(
                    title="Testing Agents",
                    url="https://example.org/testing",
                    content="Deterministic fakes make workflow tests repeatable.",
                    query="agent loop testing",
                ),
            ],
        }
    )
    events: list[tuple[str, int]] = []
    workflow = ResearchWorkflow(llm=llm, search=search)

    report = await workflow.run(
        ResearchRequest(question="How should Agent loops be tested?", depth=Depth.quick),
        on_progress=lambda stage, progress: events.append((stage, progress)),
    )

    assert len(report.sources) == 2
    assert "[1]" in report.markdown
    assert "BEGIN_UNTRUSTED_WEB_CONTENT" not in report.markdown
    assert events[0] == ("planning", 5)
    assert events[-1] == ("completed", 100)


@pytest.mark.asyncio
async def test_workflow_returns_useful_error_when_search_has_no_results() -> None:
    workflow = ResearchWorkflow(
        llm=FakeLLMProvider(plan=ResearchPlan(queries=["missing"])),
        search=FakeSearchProvider({}),
    )

    with pytest.raises(RuntimeError, match="No usable evidence"):
        await workflow.run(ResearchRequest(question="Unknown subject", depth=Depth.quick))


@pytest.mark.asyncio
async def test_workflow_uses_at_most_one_reflection_query() -> None:
    llm = FakeLLMProvider(
        plan=ResearchPlan(queries=["first"]), reflection_query="second"
    )
    search = FakeSearchProvider(
        {
            "first": [
                Evidence(
                    title="First",
                    url="https://example.com/first",
                    content="First fact",
                    query="first",
                )
            ],
            "second": [
                Evidence(
                    title="Second",
                    url="https://example.com/second",
                    content="Second fact",
                    query="second",
                )
            ],
        }
    )

    report = await ResearchWorkflow(llm=llm, search=search).run(
        ResearchRequest(question="Compare two facts", depth=Depth.standard)
    )

    assert search.queries == ["first", "second"]
    assert len(report.sources) == 2
