from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from support_agent.config import settings
from support_agent.nodes import (
    escalation_node,
    rag_node,
    responder_node,
    sentiment_node,
    tools_node,
    triage_node,
)
from support_agent.state import SupportState
from support_agent.tracing import configure_langsmith


def _route_after_triage(state: SupportState) -> str:
    category = state.get("category", "general")
    if state.get("sentiment_score", 0.0) >= 0.9 or category == "escalate":
        return "escalate"
    if category in ("billing", "refund", "account"):
        return "tools"
    return "rag"


def _route_after_responder(state: SupportState) -> str:
    if state.get("resolution_status") == "resolved":
        return "sentiment"
    if state.get("resolution_attempts", 0) >= settings.max_resolution_attempts:
        return "escalate"
    return "sentiment"


def _route_after_sentiment(state: SupportState) -> str:
    return "escalate" if state.get("escalated") else "end"


def build_graph(checkpointer: object | None = None):
    """Compile the support-agent state graph.

    Pass a checkpointer (e.g. `MemorySaver()`) to enable interrupt/resume.
    """
    configure_langsmith()

    g = StateGraph(SupportState)
    g.add_node("triage", triage_node)
    g.add_node("rag", rag_node)
    g.add_node("tools", tools_node)
    g.add_node("responder", responder_node)
    g.add_node("sentiment", sentiment_node)
    g.add_node("escalate", escalation_node)

    g.add_edge(START, "triage")
    g.add_conditional_edges(
        "triage",
        _route_after_triage,
        {"rag": "rag", "tools": "tools", "escalate": "escalate"},
    )
    g.add_edge("rag", "responder")
    g.add_edge("tools", "responder")
    g.add_conditional_edges(
        "responder",
        _route_after_responder,
        {"sentiment": "sentiment", "escalate": "escalate"},
    )
    g.add_conditional_edges(
        "sentiment",
        _route_after_sentiment,
        {"escalate": "escalate", "end": END},
    )
    g.add_edge("escalate", END)

    return g.compile(checkpointer=checkpointer)


def build_graph_with_memory():
    """Convenience: graph with an in-memory checkpointer for interrupt/resume."""
    return build_graph(checkpointer=MemorySaver())
