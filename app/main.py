"""Typer CLI for local experimentation."""

from __future__ import annotations

import json
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel

from app.config import get_settings
from app.graph import AgenticOrchestrator
from app.observability.tracing import setup_tracing

cli = typer.Typer(help="Agentic Observability CLI")
console = Console()


@cli.command()
def run(question: str = typer.Argument(..., help="User question to analyze"), conversation_id: Optional[str] = typer.Option(None, help="Thread identifier"), raw: bool = typer.Option(False, help="Print raw state payload")) -> None:
    """Execute the orchestrator once."""

    settings = get_settings()
    setup_tracing(settings)
    orchestrator = AgenticOrchestrator(settings=settings)
    state = orchestrator.invoke(question=question, conversation_id=conversation_id)

    console.print(Panel(state.get("final_answer", "No answer"), title="Final Answer", expand=False))
    console.print(Panel("\n\n".join(state.get("research_notes", [])) or "N/A", title="Research Notes"))
    console.print(Panel("\n\n".join(state.get("oracle_insights", [])) or "N/A", title="Oracle Insights"))

    if raw:
        console.print_json(data=json.dumps(state, indent=2))


if __name__ == "__main__":
    cli()
