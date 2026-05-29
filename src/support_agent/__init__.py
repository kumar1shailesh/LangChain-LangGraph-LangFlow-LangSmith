"""Customer support agent package built on LangChain + LangGraph."""

from support_agent.graph import build_graph
from support_agent.state import SupportState

__all__ = ["build_graph", "SupportState"]
__version__ = "0.1.0"
