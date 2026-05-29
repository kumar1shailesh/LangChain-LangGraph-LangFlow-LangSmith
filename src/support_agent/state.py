from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

Category = Literal["billing", "technical", "account", "refund", "general", "escalate"]


class SupportState(TypedDict, total=False):
    """Conversation + workflow state passed between graph nodes.

    `messages` accumulates with the LangGraph `add_messages` reducer so each
    node can return only the new messages it produced.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    customer_id: str | None
    category: Category
    retrieved_docs: list[str]
    sentiment_score: float
    resolution_attempts: int
    escalated: bool
    resolution_status: Literal["pending", "resolved", "escalated"]
    ticket_id: str | None
