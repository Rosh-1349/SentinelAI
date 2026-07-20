"""
Risk Scoring Engine
Combines anomaly severity, vulnerability exposure, asset criticality,
and threat confidence into a single 0-100 risk score.
"""


def compute_event_risk(anomaly_score: float, ae_score: float, asset_criticality: float) -> float:
    """Fuse Isolation Forest + Autoencoder scores, weighted by asset criticality."""
    fused = 0.55 * anomaly_score + 0.45 * ae_score
    risk = fused * (0.5 + 0.5 * asset_criticality)
    return round(min(risk, 100.0), 2)


def compute_threat_risk(severity: str, confidence: float, asset_criticality: float,
                         mitre_technique_count: int = 0) -> float:
    severity_weight = {"low": 20, "medium": 45, "high": 70, "critical": 90}.get(severity, 30)
    technique_bonus = min(mitre_technique_count * 2, 10)
    score = severity_weight * (0.4 + 0.6 * confidence) * (0.6 + 0.4 * asset_criticality)
    score += technique_bonus
    return round(min(score, 100.0), 2)


def compute_vuln_priority(cvss: float, epss: float, exploit_available: bool, criticality: float) -> float:
    """CVSS (0-10) + EPSS (0-1) + exploit availability + asset criticality -> 0-100 priority."""
    base = (cvss / 10.0) * 55
    epss_component = epss * 25
    exploit_component = 12 if exploit_available else 0
    crit_component = criticality * 8
    return round(min(base + epss_component + exploit_component + crit_component, 100.0), 2)


def overall_org_risk(threat_scores: list, vuln_scores: list) -> float:
    if not threat_scores and not vuln_scores:
        return 0.0
    t_avg = sum(threat_scores) / len(threat_scores) if threat_scores else 0
    v_avg = sum(vuln_scores) / len(vuln_scores) if vuln_scores else 0
    t_max = max(threat_scores) if threat_scores else 0
    combined = 0.4 * t_avg + 0.2 * v_avg + 0.4 * t_max
    return round(min(combined, 100.0), 2)


def risk_level(score: float) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 35:
        return "medium"
    return "low"