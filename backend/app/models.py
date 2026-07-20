import datetime as dt
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, JSON
from app.database import Base


def now():
    return dt.datetime.utcnow()


class NetworkEvent(Base):
    __tablename__ = "network_events"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=now)
    src_ip = Column(String, index=True)
    dst_ip = Column(String, index=True)
    src_port = Column(Integer)
    dst_port = Column(Integer)
    protocol = Column(String)
    bytes_sent = Column(Float)
    bytes_received = Column(Float)
    duration = Column(Float)
    packet_count = Column(Integer)
    asset_id = Column(String, index=True)
    anomaly_score = Column(Float, default=0.0)
    is_anomaly = Column(Boolean, default=False)
    detection_method = Column(String, default="")


class Threat(Base):
    __tablename__ = "threats"
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=now)
    title = Column(String)
    description = Column(Text)
    source_ip = Column(String)
    target_asset = Column(String)
    severity = Column(String)          # low/medium/high/critical
    status = Column(String, default="open")  # open/investigating/contained/resolved
    threat_actor = Column(String, default="unknown")
    confidence = Column(Float, default=0.0)
    mitre_techniques = Column(JSON, default=list)
    risk_score = Column(Float, default=0.0)
    raw_event_id = Column(Integer, nullable=True)


class Vulnerability(Base):
    __tablename__ = "vulnerabilities"
    id = Column(Integer, primary_key=True, index=True)
    cve_id = Column(String, index=True)
    asset_id = Column(String, index=True)
    description = Column(Text)
    cvss_score = Column(Float)
    epss_score = Column(Float, default=0.0)
    exploit_available = Column(Boolean, default=False)
    asset_criticality = Column(Float, default=0.5)
    priority_score = Column(Float, default=0.0)
    status = Column(String, default="open")
    discovered_at = Column(DateTime, default=now)


class IncidentAction(Base):
    __tablename__ = "incident_actions"
    id = Column(Integer, primary_key=True, index=True)
    threat_id = Column(Integer, nullable=True)
    action_type = Column(String)   # block_ip / isolate_endpoint / generate_report
    target = Column(String)
    status = Column(String, default="executed")
    executed_at = Column(DateTime, default=now)
    details = Column(JSON, default=dict)


class Asset(Base):
    __tablename__ = "assets"
    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(String, unique=True, index=True)
    name = Column(String)
    asset_type = Column(String)     # PLC / SCADA / HMI / Server / Workstation
    zone = Column(String)           # network segment / Purdue level
    criticality = Column(Float, default=0.5)
    ip_address = Column(String)


class ThreatIntelDoc(Base):
    __tablename__ = "threat_intel_docs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    source = Column(String)
    content = Column(Text)
    published_at = Column(DateTime, default=now)
    tags = Column(JSON, default=list)