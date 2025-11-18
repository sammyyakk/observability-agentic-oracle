"""FastAPI surface for the agentic orchestrator."""

from __future__ import annotations

import asyncio
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.config import get_settings
from app.graph import AgenticOrchestrator
from app.observability.tracing import setup_tracing

settings = get_settings()
setup_tracing(settings)
orchestrator = AgenticOrchestrator(settings=settings)

app = FastAPI(title="Agentic Observability API", version="1.0.0")


class QueryRequest(BaseModel):
    question: str
    conversation_id: str | None = None


@app.get("/healthz")
def healthcheck() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/queries")
async def run_query(payload: QueryRequest) -> Dict[str, Any]:
    loop = asyncio.get_running_loop()
    try:
        state = await loop.run_in_executor(
            None, orchestrator.invoke, payload.question, payload.conversation_id
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "question": payload.question,
        "final_answer": state.get("final_answer"),
        "research_notes": state.get("research_notes", []),
        "oracle_insights": state.get("oracle_insights", []),
    }
