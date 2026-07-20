"""
Prompt templates for optional LLM-backed narrative generation.
These are used only if an LLM (via langchain) is wired in for producing
human-readable incident summaries; the core detection/attribution/response
logic above is deterministic and does not require an LLM to function.
"""

INCIDENT_SUMMARY_PROMPT = """You are a SOC analyst assistant for a critical infrastructure
operator. Summarize the following incident for an executive audience in 4-6 sentences,
plain language, no jargon dumps. Include: what happened, how confident we are in
attribution, what MITRE ATT&CK techniques were involved, and what containment actions
were taken or recommended.

Event: {event}
Attribution: {attribution}
MITRE Techniques: {techniques}
Risk Score: {risk_score} ({severity})
Response Actions: {actions}
Threat Intel Context: {rag_context}
"""

RAG_ANSWER_PROMPT = """Answer the analyst's threat-intelligence question using ONLY the
provided context documents. If the context doesn't contain the answer, say so plainly.
Cite the source title for each claim.

Question: {query}

Context:
{context}
"""