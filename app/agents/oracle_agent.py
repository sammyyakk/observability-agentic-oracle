"""Oracle worker agent powered by SQLcl MCP."""

from __future__ import annotations

from dataclasses import dataclass

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.tools.sqlcl_client import SQLclMCPClient, SQLclQueryTool


@dataclass(slots=True)
class OracleAgent:
    """Agent that plans SQL and executes it through SQLcl MCP."""

    settings: Settings

    def __post_init__(self) -> None:
        self._planner = ChatOpenAI(model=self.settings.default_model, temperature=0)
        self._summarizer = ChatOpenAI(model=self.settings.default_model, temperature=0)
        self._planning_prompt = ChatPromptTemplate.from_template(
            """
            You are a senior Oracle SQL engineer. You will be given a business question and schema details.
            Produce a single SELECT statement that answers the question. Only reference the tables shown.
            The schema is:
            - support_tickets(ticket_id, customer_id, channel, priority, status, summary, created_at)
            - customer_profiles(customer_id, company_name, subscription_plan, renewal_date, account_health)
            - support_embeddings(ticket_id, chunk_id, content, embedding VECTOR(8))
            Use vector similarity via vector_distance if the question mentions "similar" or "semantic".
            Respond with ONLY the SQL.
            Question: {question}
            """
        )
        self._summarize_prompt = ChatPromptTemplate.from_template(
            """
            You executed the following SQL:
            {sql}
            And received this text result:
            {result}
            Provide a concise natural language summary with actionable steps.
            """
        )
        self._client = SQLclMCPClient(
            host=self.settings.sqlcl_mcp_host,
            port=self.settings.sqlcl_mcp_port,
            tool_name=self.settings.sqlcl_mcp_tool_name,
        )
        self._tool = SQLclQueryTool(client=self._client)

    def _build_sql(self, question: str) -> str:
        message = self._planning_prompt.format(question=question)
        sql = self._planner.invoke(message).content
        if not isinstance(sql, str):
            raise ValueError("SQL planner returned unexpected payload")
        sql = sql.strip().rstrip(";")
        if not sql.lower().startswith("select"):
            raise ValueError("Only SELECT statements are permitted for safety")
        return sql

    def run(self, question: str) -> str:
        sql = self._build_sql(question)
        result = self._tool.run(sql)
        summary_msg = self._summarize_prompt.format(sql=sql, result=result)
        return self._summarizer.invoke(summary_msg).content  # type: ignore[return-value]
