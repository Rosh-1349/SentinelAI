"""
Vulnerability Prioritization Agent (LangGraph node)
Pulls open vulnerabilities for the affected asset and ranks them so the
incident responder can see what else is exposed on that asset right now.
Priority combines CVSS, EPSS (exploit prediction), exploit availability,
and asset criticality via app.ml.risk_scoring.compute_vuln_priority.
"""
from typing import List, Dict
from sqlalchemy.orm import Session
from app.agents.state import SentinelState
from app.models import Vulnerability
from app.ml.risk_scoring import compute_vuln_priority


def get_vulns_for_asset(db: Session, asset_id: str) -> List[Dict]:
    vulns = db.query(Vulnerability).filter(
        Vulnerability.asset_id == asset_id,
        Vulnerability.status == "open",
    ).all()

    ranked = []
    for v in vulns:
        priority = compute_vuln_priority(
            cvss=v.cvss_score,
            epss=v.epss_score,
            exploit_available=v.exploit_available,
            criticality=v.asset_criticality,
        )
        ranked.append({
            "cve_id": v.cve_id,
            "asset_id": v.asset_id,
            "cvss_score": v.cvss_score,
            "epss_score": v.epss_score,
            "exploit_available": v.exploit_available,
            "priority_score": priority,
        })
    ranked.sort(key=lambda x: x["priority_score"], reverse=True)
    return ranked


def make_vuln_node(db: Session):
    """Factory so the node can carry a DB session into the LangGraph pipeline."""
    def vuln_node(state: SentinelState) -> SentinelState:
        asset_id = state["event"].get("asset_id")
        vuln_context = get_vulns_for_asset(db, asset_id) if asset_id else []

        log = state.get("log", [])
        log.append(f"[VulnAgent] found {len(vuln_context)} open vulnerabilities on {asset_id}")

        return {**state, "vuln_context": vuln_context, "log": log}
    return vuln_node