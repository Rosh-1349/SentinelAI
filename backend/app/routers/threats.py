"""
Threat Attribution Agent + orchestration endpoint.
This is where the full LangGraph pipeline (anomaly -> attribution -> vuln ->
RAG -> response) gets triggered for a network event, and where resulting
Threat records are managed.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Threat, NetworkEvent, Asset
from app.schemas import ThreatOut, NetworkEventIn
from app.agents.graph import run_pipeline
from app.ml.risk_scoring import compute_threat_risk, risk_level
from app.utils.logger import get_logger

router = APIRouter(prefix="/threats", tags=["Threat Attribution & Pipeline"])
log = get_logger("threats")


@router.post("/investigate", response_model=ThreatOut)
def investigate_event(event: NetworkEventIn, db: Session = Depends(get_db)):
    """
    Runs the full agentic pipeline on a network event:
    Anomaly Detection -> Attribution -> Vulnerability context -> RAG -> Response.
    If the event is deemed a real threat, persists a Threat record.
    """
    final_state = run_pipeline(db, event.model_dump())

    anomaly = final_state.get("anomaly_result", {})
    if not anomaly.get("is_anomaly"):
        raise HTTPException(200, detail="Event scored as benign - no threat created")

    attribution = final_state.get("attribution_result", {})
    techniques = final_state.get("mitre_techniques", [])
    asset = db.query(Asset).filter(Asset.asset_id == event.asset_id).first()
    criticality = asset.criticality if asset else 0.5

    risk_score = compute_threat_risk(
        severity=final_state.get("severity", "medium"),
        confidence=attribution.get("confidence", 0.2),
        asset_criticality=criticality,
        mitre_technique_count=len(techniques),
    )
    severity = risk_level(risk_score)

    threat = Threat(
        title=f"Anomalous activity on {event.asset_id} from {event.src_ip}",
        description=(
            f"Fused anomaly score {anomaly.get('fused_score')} detected on protocol "
            f"{event.protocol} targeting port {event.dst_port}. Attributed motivation: "
            f"{attribution.get('motivation', 'unknown')}."
        ),
        source_ip=event.src_ip,
        target_asset=event.asset_id,
        severity=severity,
        status="open",
        threat_actor=attribution.get("threat_actor", "unattributed"),
        confidence=attribution.get("confidence", 0.0),
        mitre_techniques=[t["id"] for t in techniques],
        risk_score=risk_score,
    )
    db.add(threat)
    db.commit()
    db.refresh(threat)

    log.info(f"Created threat {threat.id} severity={severity} risk={risk_score}")
    return threat


@router.get("", response_model=List[ThreatOut])
def list_threats(status: str = None, severity: str = None, limit: int = 100, db: Session = Depends(get_db)):
    q = db.query(Threat)
    if status:
        q = q.filter(Threat.status == status)
    if severity:
        q = q.filter(Threat.severity == severity)
    return q.order_by(Threat.created_at.desc()).limit(limit).all()


@router.get("/{threat_id}", response_model=ThreatOut)
def get_threat(threat_id: int, db: Session = Depends(get_db)):
    threat = db.query(Threat).filter(Threat.id == threat_id).first()
    if not threat:
        raise HTTPException(404, "Threat not found")
    return threat


@router.patch("/{threat_id}/status", response_model=ThreatOut)
def update_threat_status(threat_id: int, status: str, db: Session = Depends(get_db)):
    valid = {"open", "investigating", "contained", "resolved"}
    if status not in valid:
        raise HTTPException(400, f"status must be one of {valid}")
    threat = db.query(Threat).filter(Threat.id == threat_id).first()
    if not threat:
        raise HTTPException(404, "Threat not found")
    threat.status = status
    db.commit()
    db.refresh(threat)
    return threat