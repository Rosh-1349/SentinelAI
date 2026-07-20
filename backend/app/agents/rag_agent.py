"""
RAG Threat Intelligence Agent (LangGraph node)
Retrieves the most relevant threat-intel documents for the current event/
attribution context from ChromaDB, to ground the analyst-facing narrative.
"""
from app.agents.state import SentinelState
from app.rag.vector_store import query as vector_query


def build_query_text(state: SentinelState) -> str:
    event = state.get("event", {})
    attribution = state.get("attribution_result", {})
    parts = [
        event.get("protocol", ""),
        f"port {event.get('dst_port', '')}",
        attribution.get("threat_actor", ""),
        attribution.get("motivation", ""),
    ]
    return " ".join(p for p in parts if p)


def rag_node(state: SentinelState) -> SentinelState:
    query_text = build_query_text(state)
    results = vector_query(query_text, top_k=3)

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    context = []
    for doc, meta, dist in zip(docs, metas, distances):
        context.append({
            "title": meta.get("title", "Untitled"),
            "source": meta.get("source", "unknown"),
            "snippet": doc[:400],
            "relevance": round(1 - dist, 3) if dist is not None else None,
        })

    log = state.get("log", [])
    log.append(f"[RAGAgent] retrieved {len(context)} threat-intel documents")

    return {**state, "rag_context": context, "log": log}