from __future__ import annotations

from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunConfig,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    function_tool,
    trace,
)
from agents.decorators import input_guardrail
from week01_structured_tools.tools import safe_calculate


@function_tool
def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression without using Python eval."""

    return safe_calculate(expression)


@input_guardrail
async def reject_secret_like_input(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    """Demonstrate a deterministic boundary guardrail without another model call."""

    del ctx, agent
    text = input if isinstance(input, str) else str(input)
    contains_secret = "sk-" in text.lower() or "api_key=" in text.lower()
    return GuardrailFunctionOutput(
        output_info={"reason": "secret-like text detected" if contains_secret else "allowed"},
        tripwire_triggered=contains_secret,
    )


def build_triage_agent() -> Agent:
    math_agent = Agent(
        name="Math specialist",
        handoff_description="Handles arithmetic and explains calculations.",
        instructions="Use the calculator tool and explain the result briefly.",
        tools=[calculator],
    )
    concept_agent = Agent(
        name="Agent concept specialist",
        handoff_description="Explains AI Agent concepts.",
        instructions="Explain Agent concepts with one concrete example.",
    )
    return Agent(
        name="Learning triage agent",
        instructions="Route each question to the appropriate specialist.",
        handoffs=[math_agent, concept_agent],
        input_guardrails=[reject_secret_like_input],
    )


async def run_example(question: str) -> str:
    """Requires OPENAI_API_KEY. Tracing is grouped under one named workflow."""

    with trace("week-03-sdk-comparison"):
        result = await Runner.run(
            build_triage_agent(),
            question,
            run_config=RunConfig(
                workflow_name="week-03-sdk-comparison",
                trace_include_sensitive_data=False,
            ),
        )
    return str(result.final_output)
