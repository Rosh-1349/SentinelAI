"""
Threat Attribution Agent (LangGraph node)
Infers likely threat actor / campaign profile from event characteristics
and MITRE technique overlap with known TTP signatures. This is a rule-based
scorer designed to be swapped for an LLM-backed classifier over enriched
telemetry.
"""
from app.agents.state import SentinelState
from app.mitre.mapper import map_event_features

# lightweight known-actor TTP signatures (illustrative, for demo purposes)
ACTOR_PROFILES = [
    {
        "name": "APT-VOLT-TYPHOON-LIKE",
        "signature_ports": [502, 102, 20000],
        "signature_techniques": {"T0836", "T0855", "T0888"},
        "motivation": "Pre-positioning in critical infrastructure for future disruption",
    },
    {
        "name": "RANSOM-CRIMSON-LIKE",
        "signature_ports": [3389, 445, 22],
        "signature_techniques": {"T0866", "T0886", "T1105"},
        "motivation": "Financially motivated ransomware / extortion",
    },
    {
        "name": "INSIDER-ANOMALOUS-ACCESS",
        "signature_ports": [],
        "signature_techniques": {"T0859"},
        "motivation": "Potential misuse of valid credentials",
    },
    {
        "name": "UNKNOWN-SCANNER",
        "signature_ports": [],
        "signature_techniques": {"T1046", "T0888"},
        "motivation": "Automated reconnaissance / opportunistic scanning",
    },
]


def attribution_node(state: SentinelState) -> SentinelState:
    event = state["event"]
    techniques = map_event_features(
        protocol=event.get("protocol", "TCP"),
        dst_port=event.get("dst_port", 0),
        packet_count=event.get("packet_count", 0),
        bytes_sent=event.get("bytes_sent", 0),
    )
    technique_ids = {t["id"] for t in techniques}

    best_match, best_score = None, 0.0
    for profile in ACTOR_PROFILES:
        overlap = len(technique_ids & profile["signature_techniques"])
        port_hit = 1 if event.get("dst_port") in profile["signature_ports"] else 0
        score = overlap * 0.6 + port_hit * 0.4
        if score > best_score:
            best_score, best_match = score, profile

    if best_match is None or best_score == 0:
        attribution = {
            "threat_actor": "unattributed",
            "confidence": 0.15,
            "motivation": "Insufficient signal for attribution",
        }
    else:
        confidence = min(0.35 + best_score * 0.25, 0.95)
        attribution = {
            "threat_actor": best_match["name"],
            "confidence": round(confidence, 2),
            "motivation": best_match["motivation"],
        }

    log = state.get("log", [])
    log.append(f"[AttributionAgent] actor={attribution['threat_actor']} confidence={attribution['confidence']}")

    return {
        **state,
        "attribution_result": attribution,
        "mitre_techniques": techniques,
        "log": log,
    }