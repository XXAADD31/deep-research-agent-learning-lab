from __future__ import annotations

import pytest
from week02_agent_patterns.agents import (
    AgentLimitError,
    PlanAndSolveAgent,
    ReActAgent,
    ReflectionAgent,
)
from week02_agent_patterns.core import AgentAction, AgentFinish, FakeAgentModel, Tool


def test_react_agent_calls_allowed_tool_and_returns_answer() -> None:
    model = FakeAgentModel(
        [
            AgentAction(tool="calculator", arguments={"expression": "2 + 3"}),
            AgentFinish(answer="The result is 5."),
        ]
    )
    agent = ReActAgent(model=model, tools=[Tool.calculator()], max_steps=3)

    result = agent.run("What is 2 + 3?")

    assert result.answer == "The result is 5."
    assert result.steps == 2
    assert result.tool_calls == 1


def test_react_agent_rejects_unlisted_tool() -> None:
    model = FakeAgentModel([AgentAction(tool="shell", arguments={"command": "whoami"})])
    agent = ReActAgent(model=model, tools=[Tool.calculator()], max_steps=1)

    with pytest.raises(ValueError, match="not allowed"):
        agent.run("Run a command")


def test_react_agent_enforces_step_limit() -> None:
    actions = [AgentAction(tool="calculator", arguments={"expression": "1 + 1"})] * 3
    agent = ReActAgent(
        model=FakeAgentModel(actions), tools=[Tool.calculator()], max_steps=2
    )

    with pytest.raises(AgentLimitError, match="maximum step count"):
        agent.run("Loop forever")


def test_plan_and_solve_executes_each_planned_step() -> None:
    model = FakeAgentModel(plan=["calculate 2 + 3", "explain the result"])
    agent = PlanAndSolveAgent(model=model)

    result = agent.run("Solve and explain 2 + 3")

    assert result.steps == 2
    assert "calculate 2 + 3" in result.answer


def test_reflection_agent_improves_initial_answer_once() -> None:
    model = FakeAgentModel(drafts=["A vague answer", "A cited, clearer answer"])
    agent = ReflectionAgent(model=model, max_reflections=1)

    result = agent.run("Explain Agent loops")

    assert result.answer == "A cited, clearer answer"
    assert result.steps == 2
