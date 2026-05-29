# Architecture notes

## Why LangGraph and not a single agent loop?

A flat ReAct loop conflates three different decisions — *what kind of request
is this*, *do I need a tool*, and *should I hand off to a human*. Splitting
them into explicit graph nodes makes each one inspectable in LangSmith and
lets us route differently per category without prompt gymnastics.

## State

`SupportState` is a `TypedDict` with one accumulator (`messages`, reduced via
`add_messages`) and several scalar fields nodes overwrite. The TypedDict
shape is enforced by LangGraph at compile time, which catches mistyped keys
in node return values before runtime.

## Routing

| Edge                     | Logic                                                   |
| ------------------------ | ------------------------------------------------------- |
| `START → triage`         | Always.                                                 |
| `triage → escalate`      | Category is `escalate` OR frustration ≥ 0.9.            |
| `triage → tools`         | Category in {billing, refund, account}.                 |
| `triage → rag`           | Everything else.                                        |
| `tools / rag → responder`| Linear.                                                 |
| `responder → escalate`   | Resolution attempts ≥ `MAX_RESOLUTION_ATTEMPTS`.        |
| `responder → sentiment`  | Otherwise.                                              |
| `sentiment → escalate`   | Frustration ≥ threshold and prior attempts exhausted.   |
| `sentiment → END`        | Otherwise.                                              |
| `escalate → END`         | After human reply via `interrupt` resume.               |

## Why structured output for triage and responder?

Both nodes need machine-readable signals (category, confidence) in addition to
free text. `with_structured_output(Pydantic)` is more robust than parsing JSON
from a chat completion and works across Anthropic and OpenAI without
provider-specific code.

## Why mock tools?

The point of the demo is to show the graph, not to wire real payment systems.
The `@tool` decorators give the LLM a real schema to call against, and the
mocks return deterministic data so traces and tests are reproducible.

## Checkpointer vs no checkpointer

`build_graph()` accepts an optional checkpointer. The CLI and FastAPI server
build with `MemorySaver()` so `interrupt()` works — every node's state is
persisted under a `thread_id`, and `Command(resume=...)` picks up where the
graph paused. Production deployments should swap `MemorySaver` for the
Postgres or Redis checkpointer.

## What LangFlow adds

LangFlow is intentionally **not** the runtime. The visual flow in
[../flows/support_agent_langflow.json](../flows/support_agent_langflow.json)
is a prototyping surface for non-engineers (or for yourself) to tweak prompts
and retrieval settings. When a change works, port the prompt text back into
the corresponding node module.
