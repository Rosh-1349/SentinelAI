"""
Autonomous Incident Response Agent - action executors.

NOTE: In this reference implementation, actions are SIMULATED (logged and
recorded to the DB) rather than issuing real firewall/EDR API calls, since
that requires environment-specific integrations (firewall vendor, EDR
vendor, etc). Each function is structured so swapping in a real integration
(e.g. a Palo Alto/Fortinet firewall API call, a CrowdStrike/EDR isolate
call) only requires replacing the body — the interface and audit trail
stay the same.
"""
import datetime as dt
from typing import Dict

_BLOCKED_IPS = set()
_ISOLATED_ENDPOINTS = set()


def block_ip(ip: str) -> Dict:
    _BLOCKED_IPS.add(ip)
    return {
        "action": "block_ip",
        "target": ip,
        "result": "blocked",
        "firewall_rule": f"DENY_ALL::{ip}::{dt.datetime.utcnow().isoformat()}",
        "note": "Simulated firewall ACL push. Replace with real firewall/SOAR API call in production.",
    }


def unblock_ip(ip: str) -> Dict:
    _BLOCKED_IPS.discard(ip)
    return {"action": "unblock_ip", "target": ip, "result": "unblocked"}


def isolate_endpoint(asset_id: str) -> Dict:
    _ISOLATED_ENDPOINTS.add(asset_id)
    return {
        "action": "isolate_endpoint",
        "target": asset_id,
        "result": "isolated",
        "note": "Simulated EDR network-isolation call. Replace with real EDR agent API in production.",
    }


def restore_endpoint(asset_id: str) -> Dict:
    _ISOLATED_ENDPOINTS.discard(asset_id)
    return {"action": "restore_endpoint", "target": asset_id, "result": "restored"}


def generate_report(threat: dict) -> Dict:
    report_md = f"""# Incident Report

**Threat ID:** {threat.get('id')}
**Title:** {threat.get('title')}
**Severity:** {threat.get('severity')}
**Status:** {threat.get('status')}
**Threat Actor (attributed):** {threat.get('threat_actor')}
**Confidence:** {threat.get('confidence')}
**Risk Score:** {threat.get('risk_score')}
**Target Asset:** {threat.get('target_asset')}
**Source IP:** {threat.get('source_ip')}
**MITRE ATT&CK Techniques:** {', '.join(threat.get('mitre_techniques', []))}

## Description
{threat.get('description')}

## Recommended Actions
- Block source IP at perimeter firewall
- Isolate affected asset from OT network segment
- Rotate credentials for any accounts observed on affected asset
- Review firewall/IDS logs for the preceding 24 hours for related activity

## Timeline
- Detected: {threat.get('created_at')}
- Report generated: {dt.datetime.utcnow().isoformat()}
"""
    return {
        "action": "generate_report",
        "target": f"threat_{threat.get('id')}",
        "result": "generated",
        "report_markdown": report_md,
    }


def current_state() -> Dict:
    return {
        "blocked_ips": sorted(_BLOCKED_IPS),
        "isolated_endpoints": sorted(_ISOLATED_ENDPOINTS),
    }