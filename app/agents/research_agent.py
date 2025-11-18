"""Research worker agent using web search + summarization."""

from __future__ import annotations

import json
from dataclasses import dataclass

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.observability.tracing import get_tracer


@dataclass(slots=True)
class ResearchAgent:
    """Agent responsible for external research via web search."""

    settings: Settings

    def __post_init__(self) -> None:
        self._search = TavilySearchResults(k=5)
        self._llm = ChatOpenAI(model=self.settings.default_model, temperature=0)
        self._prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a pragmatic research analyst. Summarize the findings with citations and "
                    "highlight uncertainties.",
                ),
                (
                    "human",
                    "Question: {question}\nSearch snippets (JSON):\n{snippets}\n"
                    "Produce a 4-sentence briefing.",
                ),
            ]
        )
        self._tracer = get_tracer(__name__)

    def run(self, question: str) -> str:
        """Execute a search + summarization cycle."""

        with self._tracer.start_as_current_span("research.run"):
            snippets = self._search.run(question)
            context = json.dumps(snippets, indent=2)
            message = self._prompt.format(question=question, snippets=context)
            response = self._llm.invoke(message)
            return response.content  # type: ignore[return-value]
