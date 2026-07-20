"""
Risk Scoring Engine - API endpoints.
Provides organization-wide risk aggregation across open threats and
vulnerabilities, and per-asset risk breakdowns.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import datetime as dt

from app.database import get_db
from app.models import Threat, Vulnerability, Asset
from app.ml.risk_scoring import overall_org_risk, risk_level

router = APIRouter(prefix="/risk", tags=["Risk Scoring Engine"])


@router.get("/overview")
def risk_overview(db: Session = Depends(get_db)):
    open_threats = db.query(Threat).filter(Threat.status != "resolved").all()
    open_vulns = db.query(Vulnerability).filter(Vulnerability.status == "open").all()

    threat_scores = [t.risk_score for t in open_threats]
    vuln_scores = [v.priority_score for v in open_vulns]
    org_score = overall_org_risk(threat_scores, vuln_scores)

    return {
        "organization_risk_score": org_score,
        "organization_risk_level": risk_level(org_score),
        "open_threats": len(open_threats),
        "open_vulnerabilities": len(open_vulns),
        "avg_threat_risk": round(sum(threat_scores) / len(threat_scores), 2) if threat_scores else 0,
        "avg_vuln_priority": round(sum(vuln_scores) / len(vuln_scores), 2) if vuln_scores else 0,
    }


@router.get("/by-asset")
def risk_by_asset(db: Session = Depends(get_db)):
    assets = db.query(Asset).all()
    results = []
    for a in assets:
        threats = db.query(Threat).filter(Threat.target_asset == a.asset_id, Threat.status != "resolved").all()
        vulns = db.query(Vulnerability).filter(Vulnerability.asset_id == a.asset_id, Vulnerability.status == "open").all()
        t_scores = [t.risk_score for t in threats]
        v_scores = [v.priority_score for v in vulns]
        score = overall_org_risk(t_scores, v_scores)
        results.append({
            "asset_id": a.asset_id,
            "name": a.name,
            "asset_type": a.asset_type,
            "criticality": a.criticality,
            "open_threats": len(threats),
            "open_vulnerabilities": len(vulns),
            "risk_score": score,
            "risk_level": risk_level(score),
        })
    results.sort(key=lambda x: x["risk_score"], reverse=True)
    return {"assets": results}


@router.get("/trend")
def risk_trend(days: int = 14, db: Session = Depends(get_db)):
    """Daily org risk score trend over the requested window, derived from threat creation dates."""
    since = dt.datetime.utcnow() - dt.timedelta(days=days)
    threats = db.query(Threat).filter(Threat.created_at >= since).all()

    by_day = {}
    for t in threats:
        day = t.created_at.date().isoformat()
        by_day.setdefault(day, []).append(t.risk_score)

    trend = []
    for day in sorted(by_day.keys()):
        scores = by_day[day]
        trend.append({"date": day, "risk_score": round(sum(scores) / len(scores), 2), "threat_count": len(scores)})
    return {"trend": trend}