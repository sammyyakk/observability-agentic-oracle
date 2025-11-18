# Copilot Instructions

Welcome to the **Agentic Observability for Oracle** workspace. When using GitHub Copilot inside this repository, please follow the guardrails below so generated code stays aligned with the project vision:

1. **Python 3.12.2 baseline** – prefer modern language features (dataclasses, `typing.Annotated`, async) and keep dependencies compatible with Python 3.12 only.
2. **Framework choices are fixed** – use LangChain/LangGraph for agent orchestration, FastAPI for the API surface, Typer for CLI utilities, and OpenTelemetry for instrumentation.
3. **Respect observability hooks** – every new component should emit traces/logs via the helper in `app/observability/tracing.py`. Do not build ad-hoc logging stacks.
4. **Oracle-first data access** – server-side data interactions must go through the Oracle SQLcl MCP client in `app/tools/sqlcl_client.py`. Avoid direct `oracledb` or SQLite usage unless explicitly requested.
5. **Configuration lives in `.env`** – read secrets and connection info through `app/config.py` and never bake credentials into source code or tests.
6. **Write tests or smoke scripts** – when creating new behavior, add coverage under `tests/` or `scripts/` and wire it into CI later.
7. **Documentation matters** – accompany significant changes with README/blog updates and inline docstrings clarifying intent.

Thanks for partnering with Copilot responsibly!
