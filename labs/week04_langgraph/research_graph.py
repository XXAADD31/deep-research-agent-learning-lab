from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class DemoResearchState(TypedDict, total=False):
    question: str
    queries: list[str]
    evidence: list[str]
    reflection_count: int
    report: str


def plan_node(state: DemoResearchState) -> DemoResearchState:
    question = state["question"]
    return {"queries": [question, f"{question} evidence"]}


def search_node(state: DemoResearchState) -> DemoResearchState:
    first_query = state["queries"][0]
    return {"evidence": [f"Evidence collected for: {first_query}"]}


def reflect_node(state: DemoResearchState) -> DemoResearchState:
    count = state.get("reflection_count", 0)
    return {"reflection_count": count + 1}


def reflection_route(state: DemoResearchState) -> str:
    if len(state.get("evidence", [])) < 2 and state.get("reflection_count", 0) == 1:
        return "supplement"
    return "report"


def supplement_node(state: DemoResearchState) -> DemoResearchState:
    evidence = [*state.get("evidence", []), "Supplementary evidence after one reflection"]
    return {"evidence": evidence}


def report_node(state: DemoResearchState) -> DemoResearchState:
    bullets = "\n".join(f"- {item}" for item in state.get("evidence", []))
    return {"report": f"# {state['question']}\n\n{bullets}"}


def build_demo_graph():
    """Build a deterministic graph showing state, a conditional branch, and one reflection."""

    builder = StateGraph(DemoResearchState)
    builder.add_node("plan", plan_node)
    builder.add_node("search", search_node)
    builder.add_node("reflect", reflect_node)
    builder.add_node("supplement", supplement_node)
    builder.add_node("report", report_node)
    builder.add_edge(START, "plan")
    builder.add_edge("plan", "search")
    builder.add_edge("search", "reflect")
    builder.add_conditional_edges(
        "reflect", reflection_route, {"supplement": "supplement", "report": "report"}
    )
    builder.add_edge("supplement", "report")
    builder.add_edge("report", END)
    return builder.compile()
