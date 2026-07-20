"""
Shared state object passed between nodes in the SentinelAI LangGraph pipeline.
"""
from typing import TypedDict, List, Dict, Any, Optional


class SentinelState(TypedDict, total=False):
    event: Dict[str, Any]                 # raw network event under investigation
    anomaly_result: Dict[str, Any]         # output of Behavioral Anomaly Detection Agent
    attribution_result: Dict[str, Any]     # output of Threat Attribution Agent
    mitre_techniques: List[Dict[str, Any]]
    vuln_context: List[Dict[str, Any]]     # output of Vulnerability Prioritization Agent
    risk_score: float
    severity: str
    decision: str                          # "escalate" | "monitor" | "auto_respond"
    response_actions: List[Dict[str, Any]] # output of Incident Response Agent
    rag_context: List[Dict[str, Any]]      # supporting threat intel
    threat_id: Optional[int]
    log: List[str]