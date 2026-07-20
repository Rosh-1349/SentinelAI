"""
MITRE ATT&CK Mapper
Maps free-text threat descriptions / event characteristics to MITRE ATT&CK
(for ICS) techniques using keyword matching + simple heuristics.
"""
import json
from pathlib import Path
from typing import List, Dict
from collections import Counter

DATA_PATH = Path(__file__).parent / "attack_data.json"

with open(DATA_PATH) as f:
    _ATTACK = json.load(f)["techniques"]


def all_techniques() -> List[Dict]:
    return _ATTACK


def map_text_to_techniques(text: str, max_results: int = 5) -> List[Dict]:
    text_l = text.lower()
    scored = []
    for tech in _ATTACK:
        hits = sum(1 for kw in tech["keywords"] if kw in text_l)
        if hits > 0:
            scored.append({**tech, "match_score": hits})
    scored.sort(key=lambda x: x["match_score"], reverse=True)
    return scored[:max_results]


def map_event_features(protocol: str, dst_port: int, packet_count: int, bytes_sent: float) -> List[Dict]:
    """Heuristic mapping straight from network flow features (no text needed)."""
    hints = []
    if protocol.upper() in ("MODBUS", "DNP3"):
        hints.append("modbus write")
        hints.append("unauthorized command")
    if dst_port in (502, 20000, 44818):
        hints.append("plc manipulation")
    if packet_count > 5000:
        hints.append("flood")
    if bytes_sent > 5_000_000:
        hints.append("data exfil")
    if dst_port in (3389, 22, 5900):
        hints.append("remote access")
    text = " ".join(hints) if hints else "network scan"
    return map_text_to_techniques(text)


def build_heatmap(threat_technique_lists: List[List[str]]) -> List[Dict]:
    """Aggregate technique frequency across all threats for the heatmap chart."""
    counter = Counter()
    for techniques in threat_technique_lists:
        for t in techniques:
            counter[t] = counter[t] + 1

    tech_by_id = {t["id"]: t for t in _ATTACK}
    heatmap = []
    for tech_id, count in counter.items():
        meta = tech_by_id.get(tech_id, {"name": tech_id, "tactic": "Unknown"})
        heatmap.append({
            "technique_id": tech_id,
            "name": meta.get("name", tech_id),
            "tactic": meta.get("tactic", "Unknown"),
            "count": count,
        })
    heatmap.sort(key=lambda x: x["count"], reverse=True)
    return heatmap