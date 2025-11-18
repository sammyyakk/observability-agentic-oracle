# Agentic Observability for Oracle

Agentic Observability showcases how to wire LangGraph-based AI agents into Oracle Database via the SQLcl MCP server while capturing end-to-end telemetry with OpenTelemetry + Jaeger. The project ships with both a FastAPI surface and a Typer CLI so you can trigger the orchestrator from HTTP, scripts, or demos.

## Architecture at a Glance

```mermaid
graph TD
    U[User Prompt] -->|POST /v1/queries| API[FastAPI Layer]
    API -->|invoke| Orchestrator[LangGraph Orchestrator]
    Orchestrator --> Research[Research Worker (web search + RAG)]
    Orchestrator --> Oracle[Oracle Worker (SQLcl MCP)]
    Research --> Tavily[Tavily Search API]
    Oracle --> SQLcl[SQLcl MCP Server]
    SQLcl --> DB[(Oracle Database 23ai)]
    Orchestrator --> Synth[LLM Synthesizer]
    Orchestrator -->|OTel SDK| OTEL[OTel Collector]
    OTEL --> Jaeger[Jaeger UI]
```

- **Root agent**: LangGraph orchestrator that supervises dedicated workers.
- **Worker 1**: Research agent using Tavily web search + GPT-4o-mini summarizer (fulfills web search/RAG requirement).
- **Worker 2**: Oracle data agent that plans SQL with GPT-4o-mini and executes it through the Oracle SQLcl MCP server (fulfills Oracle requirement).
- **Observability**: The entire stack is instrumented with OpenTelemetry and exported to Jaeger via the co-located collector.

## Requirements

- Docker + Docker Compose v2
- Python 3.12.2+ if you plan to run the CLI outside containers
- Oracle account to download **SQLcl 24.3+** (required for MCP mode)
- API keys for your preferred LLM (OpenAI by default) and Tavily web search

## Getting Started

1. **Clone & configure env vars**

   ```bash
   git clone git@github.com:sammyyakk/observability-agentic-oracle.git
   cd observability-agentic-oracle
   cp .env.example .env
   # edit .env with your API keys + Oracle creds
   ```

2. **Prepare SQLcl MCP image** (Oracle licensing prevents redistribution):
   - Download `sqlcl-latest.zip` from [Oracle Software Delivery Cloud](https://www.oracle.com/database/sqldeveloper/technologies/sqlcl/).
   - Place it at `deps/sqlcl.zip`.
   - Docker will bake it into the `sqlcl-mcp` service automatically.

3. **Bring up the full stack**

   ```bash
   docker compose up --build
   ```

   Services started:

   - `agentic-app`: FastAPI server on [http://localhost:8000](http://localhost:8000)
   - `oracle-db`: Oracle Database 23ai Free with seeded demo data
   - `sqlcl-mcp`: SQLcl MCP server bound to port 2025
   - `otel-collector` + `jaeger`: telemetry pipeline + UI (Jaeger UI at [http://localhost:16686](http://localhost:16686))

4. **Trigger a query**

    ```bash
    curl -X POST http://localhost:8000/v1/queries \
       -H 'Content-Type: application/json' \
       -d '{"question": "Which enterprise customers have open Sev1 tickets?"}'
    ```

5. **Inspect traces**

   Visit [http://localhost:16686](http://localhost:16686), choose the `agentic-observability-app` service, and explore the spans for orchestrator, workers, Tavily calls, LLM activity, and SQLcl execution.

## Local CLI (optional)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main "How healthy are enterprise accounts today?"
```

## Testing & Smoke Checks

- Unit tests: `pytest`
- End-to-end smoke: `python scripts/run_smoke_test.py`
- Dockerized smoke: `docker compose run --rm agentic-app python scripts/run_smoke_test.py`

## Key Folders

| Path | Purpose |
| --- | --- |
| `app/` | Application source (config, agents, LangGraph orchestration, FastAPI/CLI) |
| `data/oracle` | Seed SQL for Oracle 23ai demo schema |
| `scripts/` | Utility scripts (smoke test, SQLcl entrypoint) |
| `blog/` | Long-form technical blog deliverable |
| `tests/` | Pytest suite |

## Troubleshooting

- **SQLcl image fails to build**: Ensure `deps/sqlcl.zip` exists and matches SQLcl 24.3+.
- **Oracle container pull denied**: Log in to the Oracle Container Registry (`docker login container-registry.oracle.com`).
- **LLM auth errors**: Double-check `.env` and confirm the key is available inside the container (`docker compose exec agentic-app env | grep OPENAI`).
- **No traces in Jaeger**: Confirm `OTEL_EXPORTER_OTLP_ENDPOINT` points to the collector (default is `http://otel-collector:4317`).

## Deliverables

- Full-stack reference implementation (this repository)
- `blog/observability-agentic-ai.md` (long-form explainer with diagrams + code snippets)
- Video walkthrough (record separately and link in README/blog once produced)

Enjoy exploring how observability, Oracle, and agentic AI work together!
