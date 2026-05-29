from __future__ import annotations

from support_agent.retriever import search_kb
from support_agent.state import SupportState


def rag_node(state: SupportState) -> dict:
    query = state["messages"][-1].content if state.get("messages") else ""
    docs = search_kb(query)
    return {
        "retrieved_docs": [
            f"[{d.metadata.get('source', 'kb')}] {d.page_content}".strip() for d in docs
        ]
    }
