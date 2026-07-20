"""
LangGraph orchestration - wires all SentinelAI agents into a single
directed pipeline:

  Anomaly Detection -> Threat Attribution -> Vulnerability Prioritization
  -> RAG Threat Intel -> Incident Response Decision

Each stage is a node operating on the shared SentinelState. Conditional
routing skips RAG/Response work for clearly-benign events to save compute.
"""
from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session

from app.agents.state import SentinelState
from app.agents.anomaly_agent import anomaly_node
from app.agents.attribution_agent import attribution_node
from app.agents.vuln_agent import make_vuln_node
from app.agents.rag_agent import rag_node
from app.agents.response_agent import response_node


def route_after_anomaly(state: SentinelState) -> str:
    """Skip the rest of the pipeline entirely if the event is clearly benign."""
    result = state.get("anomaly_result", {})
    if result.get("is_anomaly"):
        return "attribution"
    return "end"


def build_graph(db: Session):
    graph = StateGraph(SentinelState)

    graph.add_node("anomaly", anomaly_node)
    graph.add_node("attribution", attribution_node)
    graph.add_node("vuln", make_vuln_node(db))
    graph.add_node("rag", rag_node)
    graph.add_node("response", response_node)

    graph.set_entry_point("anomaly")

    graph.add_conditional_edges(
        "anomaly",
        route_after_anomaly,
        {"attribution": "attribution", "end": END},
    )
    graph.add_edge("attribution", "vuln")
    graph.add_edge("vuln", "rag")
    graph.add_edge("rag", "response")
    graph.add_edge("response", END)

    return graph.compile()


def run_pipeline(db: Session, event: dict) -> SentinelState:
    """Runs a single network event through the full agentic pipeline."""
    compiled = build_graph(db)
    initial_state: SentinelState = {"event": event, "log": []}
    final_state = compiled.invoke(initial_state)
    return final_state