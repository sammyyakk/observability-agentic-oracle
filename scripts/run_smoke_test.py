"""Minimal smoke test to verify the orchestrator wiring."""

from app.config import get_settings
from app.graph import AgenticOrchestrator
from app.observability.tracing import setup_tracing


def main() -> None:
    settings = get_settings()
    setup_tracing(settings)
    orchestrator = AgenticOrchestrator(settings=settings)
    result = orchestrator.invoke(
        question="Which enterprise customers have open Sev1 tickets and what should we do?"
    )
    print("Final answer:\n", result.get("final_answer"))


if __name__ == "__main__":
    main()
