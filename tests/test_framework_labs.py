from __future__ import annotations

import asyncio

from agents import InputGuardrailTripwireTriggered, Runner
from week03_sdk_comparison.openai_agents_example import (
    build_triage_agent,
    reject_secret_like_input,
)
from week04_langgraph.research_graph import build_demo_graph


def test_sdk_agent_exposes_tools_guardrail_and_handoffs() -> None:
    agent = build_triage_agent()
    assert len(agent.handoffs) == 2
    assert agent.input_guardrails == [reject_secret_like_input]
    assert agent.handoffs[0].tools


def test_secret_guardrail_trips_without_model_call() -> None:
    async def run() -> None:
        try:
            await Runner.run(build_triage_agent(), "My API_KEY=sk-not-a-real-key")
        except InputGuardrailTripwireTriggered:
            return
        raise AssertionError("Guardrail did not trip")

    asyncio.run(run())


def test_langgraph_demo_has_one_reflection_and_a_report() -> None:
    result = build_demo_graph().invoke({"question": "Why use explicit workflows?"})
    assert result["reflection_count"] == 1
    assert len(result["evidence"]) == 2
    assert result["report"].startswith("# Why use explicit workflows?")
