from __future__ import annotations

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from support_agent.llm import get_chat_model
from support_agent.state import SupportState

RESPONDER_SYSTEM = """You are a friendly, concise customer support agent.

Use the retrieved knowledge base snippets and any tool outputs already in the
conversation to answer. Cite a snippet only if it directly answers the
question. If the knowledge base does not have enough information, say so
honestly and offer to escalate to a human.

Guidelines:
- Be warm but not chatty. Keep the answer under ~120 words.
- Give concrete steps where possible.
- Never invent prices, SLAs, or policies that are not in the snippets.

Knowledge base snippets:
{context}
"""


class ResponderOutput(BaseModel):
    answer: str = Field(description="The reply to send to the user")
    confident: bool = Field(description="True if the KB/tools fully answer the question")


def responder_node(state: SupportState) -> dict:
    context = "\n---\n".join(state.get("retrieved_docs", [])) or "(no snippets retrieved)"
    history = state.get("messages", [])

    llm = get_chat_model(temperature=0.3).with_structured_output(ResponderOutput)
    prompt = ChatPromptTemplate.from_messages(
        [SystemMessage(content=RESPONDER_SYSTEM.format(context=context)), *history]
    )
    result: ResponderOutput = (prompt | llm).invoke({})

    attempts = state.get("resolution_attempts", 0) + 1
    return {
        "messages": [("ai", result.answer)],
        "resolution_attempts": attempts,
        "resolution_status": "resolved" if result.confident else "pending",
    }
