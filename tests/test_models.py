from __future__ import annotations

import pytest
from deep_research_agent.models import Depth, Evidence, ResearchRequest
from pydantic import ValidationError


def test_depth_budgets_are_fixed() -> None:
    assert Depth.quick.max_queries == 3
    assert Depth.quick.max_sources == 5
    assert Depth.standard.max_queries == 6
    assert Depth.standard.max_sources == 12


def test_research_question_is_trimmed_and_bounded() -> None:
    request = ResearchRequest(question="  How do Agent loops work?  ", depth=Depth.quick)
    assert request.question == "How do Agent loops work?"

    with pytest.raises(ValidationError):
        ResearchRequest(question="x" * 1001, depth=Depth.quick)


def test_evidence_requires_http_url() -> None:
    with pytest.raises(ValidationError):
        Evidence(
            title="Unsafe",
            url="file:///etc/passwd",
            content="text",
            query="test",
        )
