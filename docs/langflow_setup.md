# LangFlow setup

LangFlow is optional. The Python app runs without it. Use LangFlow when you
want to **prototype prompts visually** before committing them to the node
modules in `src/support_agent/nodes/`.

## Install

```powershell
pip install langflow
```

LangFlow pulls a lot of optional deps; expect ~5-10 minutes on first install.

## Run

```powershell
langflow run --host 127.0.0.1 --port 7860
```

Then open http://127.0.0.1:7860 in a browser.

## Load the flow

1. From the LangFlow dashboard, click **Upload**.
2. Choose `flows/support_agent_langflow.json`.
3. Open the flow. You'll see seven nodes wired in a triage + RAG + responder
   pipeline.

## Required API keys

The Anthropic nodes look for `ANTHROPIC_API_KEY` in the environment LangFlow
was launched with. To swap to OpenAI, delete the two `AnthropicModel` nodes
and drag in `OpenAIModel` nodes in their place.

## Keeping LangFlow and the code in sync

Manual sync — LangFlow is not the source of truth here.

| You changed in LangFlow      | Update this file                              |
| ---------------------------- | --------------------------------------------- |
| Triage prompt text           | `src/support_agent/nodes/triage.py`           |
| Responder prompt text        | `src/support_agent/nodes/responder.py`        |
| Retriever `k`                | `KB_TOP_K` env var (read by `config.py`)      |
| LLM model name / temperature | `.env` (`ANTHROPIC_MODEL` / `OPENAI_MODEL`)   |
