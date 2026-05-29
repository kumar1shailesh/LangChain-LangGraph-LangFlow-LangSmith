from __future__ import annotations

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from support_agent.llm import get_chat_model
from support_agent.state import Category, SupportState

TRIAGE_SYSTEM = """You are the intake triage step of a customer support agent.

Classify the user's most recent message into exactly one category:
- billing: payments, refunds, invoices, charges, subscription costs
- technical: bugs, errors, login problems, app not working, API issues
- account: profile settings, plan changes, access, SSO, data export
- refund: explicit refund requests (subset of billing that requires action)
- escalate: user explicitly asks for a human, is making a legal threat, or is reporting an outage
- general: everything else, including greetings and product questions

Also estimate the user's frustration on a 0.0-1.0 scale. Phrases like "this is
ridiculous", ALL CAPS, repeated punctuation, or threats to cancel push the
score up. A calm question is near 0.0.
"""


class TriageDecision(BaseModel):
    category: Category = Field(description="Intent category")
    frustration: float = Field(ge=0.0, le=1.0, description="Estimated frustration 0-1")
    rationale: str = Field(description="One short sentence justifying the choice")


def triage_node(state: SupportState) -> dict:
    user_msg = state["messages"][-1].content if state.get("messages") else ""
    llm = get_chat_model(temperature=0.0).with_structured_output(TriageDecision)
    prompt = ChatPromptTemplate.from_messages(
        [SystemMessage(content=TRIAGE_SYSTEM), ("human", "{message}")]
    )
    decision: TriageDecision = (prompt | llm).invoke({"message": user_msg})
    return {
        "category": decision.category,
        "sentiment_score": decision.frustration,
        "resolution_status": "pending",
        "resolution_attempts": state.get("resolution_attempts", 0),
    }
