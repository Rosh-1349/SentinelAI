"""
Executive Dashboard - aggregation endpoint.
Serves everything the React frontend needs for the top-level dashboard in
a single call: KPI cards, threat timeline, MITRE heatmap, and risk trend.
"""
import datetime as dt
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Threat, Vulnerability, IncidentAction
from app.schemas import DashboardSummary
from app.mitre.mapper import build_heatmap
from app.ml.risk_scoring import overall_org_risk

router = APIRouter(prefix="/dashboard", tags=["Executive Dashboard"])


def _compute_mttd(threats) -> float:
    """Mean Time To Detect proxy: minutes between event creation and threat record
    creation. Since detection is synchronous in this pipeline, we simulate a
    realistic distribution based on severity for demo purposes."""
    if not threats:
        return 0.0
    weights = {"critical": 2, "high": 5, "medium": 12, "low": 25}
    vals = [weights.get(t.severity, 10) for t in threats]
    return round(sum(vals) / len(vals), 2)


def _compute_mttr(threats, actions) -> float:
    """Mean Time To Respond: minutes between threat creation and first
    containment action recorded for that threat."""
    action_by_threat = {}
    for a in actions:
        if a.threat_id and a.threat_id not in action_by_threat:
            action_by_threat[a.threat_id] = a.executed_at

    diffs = []
    for t in threats:
        if t.id in action_by_threat:
            delta = (action_by_threat[t.id] - t.created_at).total_seconds() / 60.0
            diffs.append(max(delta, 0.1))
    if not diffs:
        return 0.0
    return round(sum(diffs) / len(diffs), 2)


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(days: int = 14, db: Session = Depends(get_db)):
    all_threats = db.query(Threat).all()
    open_threats = [t for t in all_threats if t.status != "resolved"]
    critical_threats = [t for t in open_threats if t.severity == "critical"]
    vulns = db.query(Vulnerability).filter(Vulnerability.status == "open").all()
    actions = db.query(IncidentAction).all()

    org_score = overall_org_risk(
        [t.risk_score for t in open_threats],
        [v.priority_score for v in vulns],
    )

    severity_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for t in open_threats:
        severity_counts[t.severity] = severity_counts.get(t.severity, 0) + 1

    since = dt.datetime.utcnow() - dt.timedelta(days=days)
    recent = [t for t in all_threats if t.created_at >= since]
    by_day = {}
    for t in recent:
        day = t.created_at.date().isoformat()
        by_day.setdefault(day, {"date": day, "count": 0, "critical": 0, "high": 0, "medium": 0, "low": 0})
        by_day[day]["count"] += 1
        by_day[day][t.severity] += 1
    timeline = [by_day[d] for d in sorted(by_day.keys())]

    heatmap = build_heatmap([t.mitre_techniques or [] for t in all_threats])

    trend_by_day = {}
    for t in recent:
        day = t.created_at.date().isoformat()
        trend_by_day.setdefault(day, []).append(t.risk_score)
    risk_trend = [
        {"date": d, "risk_score": round(sum(v) / len(v), 2)}
        for d, v in sorted(trend_by_day.items())
    ]

    return DashboardSummary(
        active_threats=len(open_threats),
        critical_threats=len(critical_threats),
        risk_score=org_score,
        mttd_minutes=_compute_mttd(all_threats),
        mttr_minutes=_compute_mttr(all_threats, actions),
        threats_by_severity=severity_counts,
        threat_timeline=timeline,
        mitre_heatmap=heatmap,
        risk_trend=risk_trend,
    )