"""LangGraph orchestrator for the multi-agent workflow."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, TypedDict

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledGraph
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.agents.oracle_agent import OracleAgent
from app.agents.research_agent import ResearchAgent
from app.config import Settings
from app.observability.tracing import get_tracer


class AgentState(TypedDict, total=False):
    question: str
    conversation_id: Optional[str]
    research_notes: List[str]
    oracle_insights: List[str]
    final_answer: Optional[str]
    messages: List[dict]


@dataclass(slots=True)
class AgenticOrchestrator:
    """Top-level orchestrator that wires together the workers."""

    settings: Settings

    def __post_init__(self) -> None:
        self._research = ResearchAgent(settings=self.settings)
        self._oracle = OracleAgent(settings=self.settings)
        self._synth_llm = ChatOpenAI(model=self.settings.default_model, temperature=0)
        self._synth_prompt = ChatPromptTemplate.from_template(
            """
            Consolidate the following research notes and Oracle insights into a single narrative.
            Emphasize observability signals, detected anomalies, and recommended actions.
            Research notes:\n{research}
            Oracle insights:\n{oracle}
            Question:\n{question}
            Answer in markdown with sections for Summary, Observability Signals, and Next Steps.
            """
        )
        self._tracer = get_tracer(__name__)
        self._graph = self._build_graph()

    def _build_graph(self) -> CompiledGraph:
        graph = StateGraph(AgentState)
        graph.add_node("research", self._research_node)
        graph.add_node("oracle", self._oracle_node)
        graph.add_node("synthesize", self._synth_node)

        graph.set_entry_point("research")
        graph.add_edge("research", "oracle")
        graph.add_edge("oracle", "synthesize")
        graph.add_edge("synthesize", END)
        return graph.compile()

    def _research_node(self, state: AgentState) -> AgentState:
        note = self._research.run(state["question"])
        notes = state.get("research_notes", []) + [note]
        return {"research_notes": notes}

    def _oracle_node(self, state: AgentState) -> AgentState:
        insight = self._oracle.run(state["question"])
        insights = state.get("oracle_insights", []) + [insight]
        return {"oracle_insights": insights}

    def _synth_node(self, state: AgentState) -> AgentState:
        research = "\n\n".join(state.get("research_notes", [])) or "No research context."
        oracle = "\n\n".join(state.get("oracle_insights", [])) or "No Oracle insight."
        prompt = self._synth_prompt.format(
            research=research,
            oracle=oracle,
            question=state["question"],
        )
        with self._tracer.start_as_current_span("synthesize.answer"):
            response = self._synth_llm.invoke(prompt)
        if isinstance(response.content, str):
            answer = response.content
        else:
            answer = "".join(chunk for chunk in response.content if isinstance(chunk, str))
        return {"final_answer": answer}

    def invoke(self, question: str, conversation_id: Optional[str] = None) -> AgentState:
        initial_state: AgentState = {
            "question": question,
            "conversation_id": conversation_id,
            "research_notes": [],
            "oracle_insights": [],
        }
        result = self._graph.invoke(initial_state)
        return result
