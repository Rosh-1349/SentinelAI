"""
Autonomous Incident Response Agent (LangGraph node)
Decides whether to auto-respond, escalate, or monitor based on fused risk
score, and — if authorized — executes containment actions (block IP /
isolate endpoint) via app.incident_response.actions.
"""
from app.agents.state import SentinelState
from app.incident_response import actions as ir_actions
from app.ml.risk_scoring import compute_threat_risk, risk_level


def decide_and_respond(state: SentinelState, auto_respond: bool = True) -> SentinelState:
    event = state["event"]
    attribution = state.get("attribution_result", {})
    techniques = state.get("mitre_techniques", [])

    severity = risk_level(state.get("anomaly_result", {}).get("fused_score", 0))
    risk_score = compute_threat_risk(
        severity=severity,
        confidence=attribution.get("confidence", 0.2),
        asset_criticality=0.7,  # overridden by caller with real asset criticality when known
        mitre_technique_count=len(techniques),
    )

    if risk_score >= 80:
        decision = "auto_respond"
    elif risk_score >= 50:
        decision = "escalate"
    else:
        decision = "monitor"

    response_actions = []
    if decision == "auto_respond" and auto_respond:
        response_actions.append(ir_actions.block_ip(event.get("src_ip", "0.0.0.0")))
        response_actions.append(ir_actions.isolate_endpoint(event.get("asset_id", "unknown")))

    log = state.get("log", [])
    log.append(f"[ResponseAgent] decision={decision} risk_score={risk_score} actions={len(response_actions)}")

    return {
        **state,
        "risk_score": risk_score,
        "severity": severity,
        "decision": decision,
        "response_actions": response_actions,
        "log": log,
    }


def response_node(state: SentinelState) -> SentinelState:
    return decide_and_respond(state, auto_respond=True)