from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    """A validated tool request produced by a model."""

    name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    name: str
    output: str
    ok: bool = True


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    function: Callable[..., str]

    def invoke(self, arguments: dict[str, Any]) -> ToolResult:
        try:
            return ToolResult(name=self.name, output=self.function(**arguments))
        except (TypeError, ValueError) as exc:
            return ToolResult(name=self.name, output=str(exc), ok=False)


_BINARY_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def safe_calculate(expression: str) -> str:
    """Evaluate a deliberately small arithmetic grammar without ``eval``."""

    def evaluate(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            return _BINARY_OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -evaluate(node.operand)
        raise ValueError("Only basic arithmetic is allowed")

    if len(expression) > 100:
        raise ValueError("Expression is too long")
    value = evaluate(ast.parse(expression, mode="eval"))
    return str(int(value)) if value.is_integer() else str(value)


_WEATHER = {
    "北京": "晴，26°C",
    "上海": "多云，28°C",
    "Beijing": "Sunny, 26°C",
    "Shanghai": "Cloudy, 28°C",
}


def demo_weather(city: str) -> str:
    """Return fixed demo data; this Week 1 tool has no network side effects."""

    return _WEATHER.get(city, f"No demo weather data for {city}")


TOOLS = {
    "calculator": ToolDefinition("calculator", "Evaluate basic arithmetic", safe_calculate),
    "weather": ToolDefinition("weather", "Read fixed demonstration weather", demo_weather),
}


def dispatch_tool(call: ToolCall) -> ToolResult:
    tool = TOOLS.get(call.name)
    if tool is None:
        raise ValueError(f"Tool '{call.name}' is not allowed")
    return tool.invoke(call.arguments)
