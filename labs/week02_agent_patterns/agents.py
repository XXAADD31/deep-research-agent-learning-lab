from __future__ import annotations

from dataclasses import dataclass

from week02_agent_patterns.core import (
    AgentAction,
    AgentFinish,
    AgentModel,
    AgentResult,
    Tool,
)


class AgentLimitError(RuntimeError):
    pass


@dataclass
class ReActAgent:
    model: AgentModel
    tools: list[Tool]
    max_steps: int = 8

    def run(self, question: str) -> AgentResult:
        allowed = {tool.name: tool for tool in self.tools}
        observations: list[str] = []
        tool_calls = 0

        for step in range(1, self.max_steps + 1):
            decision = self.model.decide(question, observations)
            if isinstance(decision, AgentFinish):
                return AgentResult(
                    answer=decision.answer,
                    steps=step,
                    tool_calls=tool_calls,
                    observations=tuple(observations),
                )
            if not isinstance(decision, AgentAction):
                raise TypeError("Model returned an unsupported decision")
            tool = allowed.get(decision.tool)
            if tool is None:
                raise ValueError(f"Tool '{decision.tool}' is not allowed")
            try:
                observation = tool.function(**decision.arguments)
            except (TypeError, ValueError) as exc:
                observation = f"tool_error: {exc}"
            observations.append(observation)
            tool_calls += 1

        raise AgentLimitError("Agent reached the maximum step count")


@dataclass
class PlanAndSolveAgent:
    model: AgentModel

    def run(self, question: str) -> AgentResult:
        plan = self.model.make_plan(question)
        results: list[str] = []
        for step in plan:
            results.append(self.model.solve_step(step, results))
        return AgentResult(answer="\n".join(results), steps=len(plan))


@dataclass
class ReflectionAgent:
    model: AgentModel
    max_reflections: int = 1

    def run(self, question: str) -> AgentResult:
        answer = self.model.draft(question)
        for _ in range(self.max_reflections):
            answer = self.model.draft(question, answer)
        return AgentResult(answer=answer, steps=1 + self.max_reflections)
