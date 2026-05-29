# Customer Support Agent — LangChain · LangGraph · LangFlow · LangSmith

A production-style customer-support agent that triages incoming requests,
answers from a knowledge base, calls real tools when needed, monitors
sentiment, and escalates to a human via LangGraph's interrupt mechanism.

All four parts of the LangChain stack are wired in:

| Layer       | Used for                                                        |
| ----------- | --------------------------------------------------------------- |
| LangChain   | Chat models, prompts, tool decorators, retrievers, splitters    |
| LangGraph   | Stateful graph: triage → RAG/tools → responder → sentiment → escalate, with human-in-the-loop interrupt + checkpoint |
| LangFlow    | Visual companion flow in [flows/](flows/) for prompt prototyping |
| LangSmith   | Optional tracing of every node + LLM call via env vars          |

## Architecture

```
                    ┌────────┐
       user ───────▶│ triage │── category, frustration ──┐
                    └───┬────┘                           │
              billing/refund/account                     │ escalate / very high frustration
                       │                                 │
                       ▼                                 │
                   ┌───────┐    other intents            │
                   │ tools │◀───────────┐                │
                   └───┬───┘            │                │
                       │            ┌───┴───┐            │
                       │            │  rag  │            │
                       │            └───┬───┘            │
                       └────────────────┤                │
                                        ▼                │
                                 ┌────────────┐          │
                                 │ responder  │          │
                                 └─────┬──────┘          │
                       not confident   │   confident     │
                                       ▼                 │
                                 ┌────────────┐          │
                                 │ sentiment  │          │
                                 └─────┬──────┘          │
                                       │ frustrated      │
                                       └───────▶ ┌───────▼─────┐
                                                 │  escalate   │
                                                 │ (interrupt) │
                                                 └─────────────┘
```

## Quickstart

```powershell
# 1. Setup
cd "LangGraph app"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# edit .env: set LLM_PROVIDER + the matching API key

# 2. One-shot question
python -m app.cli ask "I was charged twice on my card last week"

# 3. Interactive chat
python -m app.cli chat --customer-id CUST-002

# 4. HTTP server (streaming + resume endpoints)
python -m app.server
# then:
curl -X POST http://127.0.0.1:8000/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\": \"my login isn't working\"}"
```

## LLM provider switch

Set `LLM_PROVIDER=anthropic` or `LLM_PROVIDER=openai` in `.env`. The factory
in [src/support_agent/llm.py](src/support_agent/llm.py) returns the right
client. All nodes are provider-agnostic — they only depend on the LangChain
`BaseChatModel` interface.

## LangSmith tracing

Set these in `.env`:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_...
LANGCHAIN_PROJECT=support-agent
```

Every node invocation, LLM call, retrieval, and tool call shows up as a span
in your LangSmith project — no extra code needed.

## Human-in-the-loop

When the graph reaches `escalate`, it calls `langgraph.types.interrupt(...)`.
The CLI prompts a human operator for a reply; the FastAPI server returns the
interrupt payload and waits for `POST /resume`. Resuming uses
`Command(resume=<reply>)` so the agent stitches the human reply back into the
conversation transparently.

## Project layout

```
LangGraph app/
├── app/                       # CLI + FastAPI entrypoints
│   ├── cli.py
│   └── server.py
├── src/support_agent/
│   ├── config.py              # pydantic settings (env-driven)
│   ├── state.py               # TypedDict graph state
│   ├── llm.py                 # provider-agnostic chat model factory
│   ├── tools.py               # @tool: order lookup, account, ticket
│   ├── retriever.py           # Chroma + MD splitter
│   ├── tracing.py             # LangSmith env wiring
│   ├── graph.py               # StateGraph + routing
│   ├── nodes/                 # triage, rag, tools, responder, sentiment, escalate
│   └── knowledge_base/        # *.md docs ingested into Chroma
├── flows/
│   └── support_agent_langflow.json   # LangFlow companion
├── tests/                     # pytest suite
└── docs/                      # architecture + LangFlow setup
```

## Tests

```powershell
pip install -e .
pytest
```

`test_graph.py` compiles the graph and inspects node names — no API key
required. `test_tools.py` exercises the mock backends. The retriever test
is skipped by default because it pulls an embedding model on first run.

## License

MIT
