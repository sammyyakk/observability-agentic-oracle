"""Centralized settings management."""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Project-wide configuration sourced from environment variables."""

    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    tavily_api_key: Optional[str] = Field(default=None, alias="TAVILY_API_KEY")
    default_model: str = Field(default="gpt-4o-mini", alias="DEFAULT_MODEL")

    oracle_user: str = Field(default="observability_app", alias="ORACLE_USER")
    oracle_password: str = Field(default="supersecret", alias="ORACLE_PASSWORD")
    oracle_connect_descriptor: str = Field(
        default="//oracle-db:1521/FREEPDB1", alias="ORACLE_CONNECT_DESCRIPTOR"
    )
    oracle_wallet_path: Optional[str] = Field(default=None, alias="ORACLE_WALLET_PATH")

    sqlcl_mcp_host: str = Field(default="sqlcl-mcp", alias="SQLCL_MCP_HOST")
    sqlcl_mcp_port: int = Field(default=2025, alias="SQLCL_MCP_PORT")
    sqlcl_mcp_tool_name: str = Field(default="oracle.sql.run", alias="SQLCL_MCP_TOOL_NAME")

    otel_exporter_otlp_endpoint: str = Field(
        default="http://otel-collector:4317", alias="OTEL_EXPORTER_OTLP_ENDPOINT"
    )
    otel_service_name: str = Field(default="agentic-observability-app", alias="OTEL_SERVICE_NAME")
    otel_exporter_otlp_timeout: int = Field(default=15, alias="OTEL_EXPORTER_OTLP_TIMEOUT")

    environment: str = Field(default="local")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""

    return Settings()  # type: ignore[call-arg]
