from __future__ import annotations

from langgraph.types import interrupt

from support_agent.state import SupportState
from support_agent.tools import create_support_ticket


def escalation_node(state: SupportState) -> dict:
    """Open a ticket and pause for human review via LangGraph's `interrupt`.

    When the graph is resumed with `Command(resume=<reply>)`, that reply is
    appended as the assistant message. If run without a checkpointer (e.g. in
    the simple CLI), the interrupt raises and we fall back to a canned reply.
    """
    last_user = ""
    for msg in reversed(state.get("messages", [])):
        if getattr(msg, "type", None) == "human":
            last_user = msg.content
            break

    ticket = create_support_ticket.invoke(
        {
            "subject": f"[{state.get('category', 'general')}] escalation from agent",
            "description": last_user or "(no user message captured)",
            "priority": "high" if state.get("sentiment_score", 0) >= 0.8 else "normal",
        }
    )

    try:
        human_reply = interrupt(
            {
                "reason": "Escalating to human agent",
                "ticket": ticket,
                "last_user_message": last_user,
            }
        )
    except Exception:
        human_reply = (
            f"I've opened ticket {ticket['ticket_id']} and a human teammate will follow up "
            f"shortly (ETA ~{ticket['queue_eta_minutes']} min). Sorry for the trouble!"
        )

    return {
        "messages": [("ai", human_reply)],
        "ticket_id": ticket["ticket_id"],
        "escalated": True,
        "resolution_status": "escalated",
    }
