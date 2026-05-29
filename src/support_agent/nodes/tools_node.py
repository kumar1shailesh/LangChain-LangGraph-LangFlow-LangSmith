from __future__ import annotations

from langchain_core.messages import AIMessage, ToolMessage

from support_agent.llm import get_chat_model
from support_agent.state import SupportState
from support_agent.tools import ALL_TOOLS

_TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}


def tools_node(state: SupportState) -> dict:
    """Decide whether tool calls are needed; execute them; return tool messages.

    Uses a tool-calling LLM. If the model returns tool calls, we execute each
    against our mock backend and append `ToolMessage`s.
    """
    llm = get_chat_model(temperature=0.0).bind_tools(ALL_TOOLS)
    ai: AIMessage = llm.invoke(state["messages"])

    new_messages: list = [ai]
    if not getattr(ai, "tool_calls", None):
        return {"messages": new_messages}

    for call in ai.tool_calls:
        tool = _TOOLS_BY_NAME.get(call["name"])
        if not tool:
            new_messages.append(
                ToolMessage(content=f"Unknown tool: {call['name']}", tool_call_id=call["id"])
            )
            continue
        try:
            result = tool.invoke(call["args"])
        except Exception as exc:  # surface tool errors back to the model
            result = {"error": str(exc)}
        new_messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    return {"messages": new_messages}
