from __future__ import annotations

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from pydantic import BaseModel, Field
from week01_structured_tools.tools import safe_calculate


class AgentAction(BaseModel):
    tool: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class AgentFinish(BaseModel):
    answer: str


AgentDecision = AgentAction | AgentFinish


class AgentModel(Protocol):
    def decide(self, question: str, observations: list[str]) -> AgentDecision: ...

    def make_plan(self, question: str) -> list[str]: ...

    def solve_step(self, step: str, prior_results: list[str]) -> str: ...

    def draft(self, question: str, previous: str | None = None) -> str: ...


@dataclass(frozen=True)
class Tool:
    name: str
    function: Callable[..., str]

    @classmethod
    def calculator(cls) -> Tool:
        return cls(name="calculator", function=safe_calculate)


@dataclass(frozen=True)
class AgentResult:
    answer: str
    steps: int
    tool_calls: int = 0
    observations: tuple[str, ...] = field(default_factory=tuple)


class FakeAgentModel:
    """Scripted model used to make Agent behavior deterministic in tests."""

    def __init__(
        self,
        decisions: list[AgentDecision] | None = None,
        *,
        plan: list[str] | None = None,
        drafts: list[str] | None = None,
    ) -> None:
        self._decisions = deque(decisions or [])
        self._plan = plan or []
        self._drafts = deque(drafts or [])

    def decide(self, question: str, observations: list[str]) -> AgentDecision:
        if not self._decisions:
            return AgentFinish(answer=observations[-1] if observations else question)
        return self._decisions.popleft()

    def make_plan(self, question: str) -> list[str]:
        return list(self._plan or [question])

    def solve_step(self, step: str, prior_results: list[str]) -> str:
        return f"completed: {step}"

    def draft(self, question: str, previous: str | None = None) -> str:
        if self._drafts:
            return self._drafts.popleft()
        return previous or question
