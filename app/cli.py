from __future__ import annotations

import uuid

import typer
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from support_agent.graph import build_graph_with_memory

app = typer.Typer(add_completion=False, help="Customer support agent CLI")
console = Console()


def _print_state(state: dict) -> None:
    cat = state.get("category", "?")
    score = state.get("sentiment_score", 0.0)
    attempts = state.get("resolution_attempts", 0)
    status = state.get("resolution_status", "pending")
    console.print(
        f"[dim]category={cat} | frustration={score:.2f} | attempts={attempts} | status={status}[/dim]"
    )


@app.command()
def chat(customer_id: str = typer.Option("CUST-001", help="Customer ID for the session")) -> None:
    """Interactive chat with the support agent."""
    console.print(Panel.fit("Support Agent — type 'exit' to quit", style="cyan"))
    graph = build_graph_with_memory()
    thread_id = str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}}

    while True:
        user = Prompt.ask("[bold green]you[/bold green]")
        if user.strip().lower() in {"exit", "quit"}:
            console.print("[dim]bye![/dim]")
            return

        result = graph.invoke(
            {"messages": [HumanMessage(content=user)], "customer_id": customer_id}, cfg
        )

        if "__interrupt__" in result:
            payload = result["__interrupt__"][0].value
            console.print(
                Panel(
                    f"[yellow]Escalation requested[/yellow]\n"
                    f"Ticket: {payload['ticket']['ticket_id']} "
                    f"(priority={payload['ticket']['priority']})\n"
                    f"Reason: {payload['reason']}",
                    style="yellow",
                )
            )
            human_reply = Prompt.ask("[bold magenta]human agent reply[/bold magenta]")
            result = graph.invoke(Command(resume=human_reply), cfg)

        final = result["messages"][-1].content if result.get("messages") else "(no reply)"
        console.print(Panel(final, title="agent", style="blue"))
        _print_state(result)


@app.command()
def ask(
    message: str = typer.Argument(..., help="One-shot question"),
    customer_id: str = typer.Option("CUST-001"),
) -> None:
    """Send a single message and print the reply."""
    graph = build_graph_with_memory()
    cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
    result = graph.invoke(
        {"messages": [HumanMessage(content=message)], "customer_id": customer_id}, cfg
    )
    reply = result["messages"][-1].content if result.get("messages") else "(no reply)"
    console.print(Panel(reply, title="agent", style="blue"))
    _print_state(result)


if __name__ == "__main__":
    app()
