# LangFlow flow

`support_agent_langflow.json` is a visual companion to the LangGraph pipeline
in [src/support_agent/graph.py](../src/support_agent/graph.py). It mirrors the
core path: user message → triage prompt → KB retrieval → responder LLM.

The visual flow does **not** include the human-in-the-loop interrupt or the
tool-calling branch — those are handled in code by the LangGraph runtime.
Treat this file as a teaching aid and a place to prototype prompt tweaks
before porting them back to `nodes/`.

## Import

1. `pip install langflow` (optional — heavy install, not in `requirements.txt`
   by default).
2. `langflow run` and open http://127.0.0.1:7860.
3. Click *Upload* and select `support_agent_langflow.json`.
4. Add your `ANTHROPIC_API_KEY` (or swap the Anthropic model nodes for OpenAI).
5. Point the Chroma node's `persist_directory` at your own KB if you want to
   reuse the vector store created by the Python app.

## Sync workflow

When you change prompts in LangFlow you like, copy the prompt text back into
the corresponding node in [src/support_agent/nodes/](../src/support_agent/nodes/)
so the LangGraph runtime picks up the change.
