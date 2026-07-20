"""
Autonomous Incident Response Agent - API endpoints.
Exposes manual/override controls for block IP, isolate endpoint, and
report generation, on top of the automated actions triggered by the
LangGraph response node.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import IncidentAction, Threat
from app.schemas import IncidentActionRequest, IncidentActionOut
from app.incident_response import actions as ir_actions
from app.utils.logger import get_logger

router = APIRouter(prefix="/incident-response", tags=["Autonomous Incident Response"])
log = get_logger("incident_response")

_DISPATCH = {
    "block_ip": lambda target: ir_actions.block_ip(target),
    "isolate_endpoint": lambda target: ir_actions.isolate_endpoint(target),
}


@router.post("/execute", response_model=IncidentActionOut)
def execute_action(req: IncidentActionRequest, db: Session = Depends(get_db)):
    if req.action_type == "generate_report":
        if req.threat_id is None:
            raise HTTPException(400, "threat_id is required for generate_report")
        threat = db.query(Threat).filter(Threat.id == req.threat_id).first()
        if not threat:
            raise HTTPException(404, "Threat not found")
        threat_dict = {
            "id": threat.id, "title": threat.title, "severity": threat.severity,
            "status": threat.status, "threat_actor": threat.threat_actor,
            "confidence": threat.confidence, "risk_score": threat.risk_score,
            "target_asset": threat.target_asset, "source_ip": threat.source_ip,
            "mitre_techniques": threat.mitre_techniques, "description": threat.description,
            "created_at": str(threat.created_at),
        }
        result = ir_actions.generate_report(threat_dict)
    elif req.action_type in _DISPATCH:
        result = _DISPATCH[req.action_type](req.target)
    else:
        raise HTTPException(400, f"Unknown action_type '{req.action_type}'")

    db_action = IncidentAction(
        threat_id=req.threat_id,
        action_type=req.action_type,
        target=req.target,
        status="executed",
        details=result,
    )
    db.add(db_action)

    if req.threat_id and req.action_type in ("block_ip", "isolate_endpoint"):
        threat = db.query(Threat).filter(Threat.id == req.threat_id).first()
        if threat:
            threat.status = "contained"

    db.commit()
    db.refresh(db_action)

    log.info(f"Executed {req.action_type} on {req.target}")
    return db_action


@router.get("/actions", response_model=List[IncidentActionOut])
def list_actions(threat_id: int = None, db: Session = Depends(get_db)):
    q = db.query(IncidentAction)
    if threat_id is not None:
        q = q.filter(IncidentAction.threat_id == threat_id)
    return q.order_by(IncidentAction.executed_at.desc()).all()


@router.get("/state")
def get_state():
    return ir_actions.current_state()