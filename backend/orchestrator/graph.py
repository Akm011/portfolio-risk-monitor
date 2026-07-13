"""LangGraph orchestrator with compliance human-in-the-loop interrupt."""

from __future__ import annotations

from typing import Any, Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from backend.agents.compliance import run_compliance_check
from backend.agents.data_ingestion import run_data_ingestion
from backend.agents.news_sentiment import run_news_sentiment
from backend.agents.report_generation import run_report_generation
from backend.agents.risk_analysis import run_risk_analysis
from backend.schemas.state import AgentState


def _route_after_compliance(state: AgentState) -> Literal["human_review", "report"]:
    if state.get("breach_detected") and not state.get("human_approved"):
        return "human_review"
    return "report"


def _route_after_review(state: AgentState) -> Literal["report", "end"]:
    if state.get("human_approved"):
        return "report"
    return "end"


def human_review_node(state: AgentState) -> dict[str, Any]:
    """Pause pipeline until a reviewer approves or rejects the breach."""
    decision = interrupt(
        {
            "message": "Compliance breach detected. Approve to continue to report generation.",
            "compliance_flags": [f.model_dump() for f in state.get("compliance_flags", [])],
            "session_id": state.get("session_id"),
        }
    )
    approved = bool(decision.get("approved", False)) if isinstance(decision, dict) else False
    return {"human_approved": approved}


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("data_ingestion", run_data_ingestion)
    graph.add_node("risk_analysis", run_risk_analysis)
    graph.add_node("news_sentiment", run_news_sentiment)
    graph.add_node("compliance", run_compliance_check)
    graph.add_node("human_review", human_review_node)
    graph.add_node("report_generation", run_report_generation)

    graph.add_edge(START, "data_ingestion")
    graph.add_edge("data_ingestion", "risk_analysis")
    graph.add_edge("risk_analysis", "news_sentiment")
    graph.add_edge("news_sentiment", "compliance")
    graph.add_conditional_edges(
        "compliance",
        _route_after_compliance,
        {
            "human_review": "human_review",
            "report": "report_generation",
        },
    )
    graph.add_conditional_edges(
        "human_review",
        _route_after_review,
        {
            "report": "report_generation",
            "end": END,
        },
    )
    graph.add_edge("report_generation", END)

    memory = MemorySaver()
    return graph.compile(checkpointer=memory, interrupt_before=[])


compiled_graph = build_graph()
