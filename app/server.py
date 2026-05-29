from __future__ import annotations

import json
import uuid
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel

from support_agent.config import settings
from support_agent.graph import build_graph_with_memory

api = FastAPI(title="Support Agent", version="0.1.0")
_GRAPH = build_graph_with_memory()


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None
    customer_id: str = "CUST-001"


class ResumeRequest(BaseModel):
    thread_id: str
    human_reply: str


class ChatResponse(BaseModel):
    thread_id: str
    reply: str
    category: str | None = None
    sentiment_score: float | None = None
    escalated: bool = False
    ticket_id: str | None = None
    interrupt: dict | None = None


def _to_response(thread_id: str, result: dict) -> ChatResponse:
    interrupt_payload = None
    if "__interrupt__" in result:
        interrupt_payload = result["__interrupt__"][0].value
    reply = ""
    if result.get("messages"):
        reply = result["messages"][-1].content
    return ChatResponse(
        thread_id=thread_id,
        reply=reply,
        category=result.get("category"),
        sentiment_score=result.get("sentiment_score"),
        escalated=bool(result.get("escalated")),
        ticket_id=result.get("ticket_id"),
        interrupt=interrupt_payload,
    )


@api.get("/health")
def health() -> dict:
    return {"ok": True, "provider": settings.llm_provider}


@api.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    thread_id = req.thread_id or str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}}
    result = _GRAPH.invoke(
        {"messages": [HumanMessage(content=req.message)], "customer_id": req.customer_id}, cfg
    )
    return _to_response(thread_id, result)


@api.post("/resume", response_model=ChatResponse)
def resume(req: ResumeRequest) -> ChatResponse:
    cfg = {"configurable": {"thread_id": req.thread_id}}
    try:
        result = _GRAPH.invoke(Command(resume=req.human_reply), cfg)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return _to_response(req.thread_id, result)


@api.post("/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    thread_id = req.thread_id or str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}}

    async def gen() -> AsyncIterator[bytes]:
        async for event in _GRAPH.astream(
            {"messages": [HumanMessage(content=req.message)], "customer_id": req.customer_id},
            cfg,
            stream_mode="updates",
        ):
            payload = {"thread_id": thread_id, "event": event}
            yield (json.dumps(payload, default=str) + "\n").encode("utf-8")

    return StreamingResponse(gen(), media_type="application/x-ndjson")


def main() -> None:
    import uvicorn

    uvicorn.run(
        "app.server:api",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    main()
