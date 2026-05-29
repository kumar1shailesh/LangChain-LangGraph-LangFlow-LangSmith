from __future__ import annotations

from support_agent.config import settings
from support_agent.state import SupportState


def sentiment_node(state: SupportState) -> dict:
    """Post-response check: if the user is frustrated AND we have already tried
    a couple of answers, flag for escalation. This is intentionally simple and
    deterministic — the LLM-derived sentiment score already lives in state.
    """
    score = state.get("sentiment_score", 0.0)
    attempts = state.get("resolution_attempts", 0)

    should_escalate = (
        score >= settings.frustration_threshold
        and attempts >= settings.max_resolution_attempts
        and state.get("resolution_status") != "resolved"
    )
    return {"escalated": should_escalate}
