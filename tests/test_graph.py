from __future__ import annotations

from support_agent.graph import build_graph
from support_agent.state import SupportState


def test_graph_compiles():
    graph = build_graph()
    assert graph is not None


def test_graph_has_expected_nodes():
    graph = build_graph()
    nodes = set(graph.get_graph().nodes.keys())
    assert {"triage", "rag", "tools", "responder", "sentiment", "escalate"} <= nodes


def test_state_typed_dict_accepts_partial():
    state: SupportState = {"messages": [], "category": "billing"}
    assert state["category"] == "billing"
