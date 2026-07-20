import datetime as dt
from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class NetworkEventIn(BaseModel):
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    bytes_sent: float
    bytes_received: float
    duration: float
    packet_count: int
    asset_id: str


class NetworkEventOut(NetworkEventIn):
    id: int
    timestamp: dt.datetime
    anomaly_score: float
    is_anomaly: bool
    detection_method: str

    class Config:
        from_attributes = True


class ThreatOut(BaseModel):
    id: int
    created_at: dt.datetime
    title: str
    description: str
    source_ip: Optional[str] = None
    target_asset: Optional[str] = None
    severity: str
    status: str
    threat_actor: str
    confidence: float
    mitre_techniques: List[str] = []
    risk_score: float

    class Config:
        from_attributes = True


class VulnerabilityOut(BaseModel):
    id: int
    cve_id: str
    asset_id: str
    description: str
    cvss_score: float
    epss_score: float
    exploit_available: bool
    asset_criticality: float
    priority_score: float
    status: str

    class Config:
        from_attributes = True


class IncidentActionRequest(BaseModel):
    threat_id: Optional[int] = None
    action_type: str  # block_ip | isolate_endpoint | generate_report
    target: str


class IncidentActionOut(BaseModel):
    id: int
    threat_id: Optional[int]
    action_type: str
    target: str
    status: str
    executed_at: dt.datetime
    details: Dict[str, Any] = {}

    class Config:
        from_attributes = True


class RAGQuery(BaseModel):
    query: str
    top_k: int = 4


class RAGResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]


class DigitalTwinSimRequest(BaseModel):
    entry_asset: str
    max_hops: int = 4


class DashboardSummary(BaseModel):
    active_threats: int
    critical_threats: int
    risk_score: float
    mttd_minutes: float
    mttr_minutes: float
    threats_by_severity: Dict[str, int]
    threat_timeline: List[Dict[str, Any]]
    mitre_heatmap: List[Dict[str, Any]]
    risk_trend: List[Dict[str, Any]]