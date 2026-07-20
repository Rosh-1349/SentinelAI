"""
Seeds SQLite with sample assets, network events (baseline + anomalies),
vulnerabilities, and threat-intel documents, then trains the anomaly
detection baseline and ingests threat intel into ChromaDB.

Run with:  python seed_data.py
"""
import json
import random
from pathlib import Path

from app.database import Base, engine, SessionLocal
from app.models import Asset, NetworkEvent, Vulnerability, ThreatIntelDoc
from app.rag.ingest import ingest_sample_intel

DATA_DIR = Path(__file__).parent / "app" / "data"

random.seed(42)


def seed_assets(db):
    with open(DATA_DIR / "sample_assets.json") as f:
        assets = json.load(f)
    for a in assets:
        if not db.query(Asset).filter(Asset.asset_id == a["asset_id"]).first():
            db.add(Asset(
                asset_id=a["asset_id"], name=a["name"], asset_type=a["asset_type"],
                zone=a["zone"], criticality=a["criticality"], ip_address=a["ip_address"],
            ))
    db.commit()
    print(f"Seeded {len(assets)} assets")


def seed_network_events(db):
    with open(DATA_DIR / "sample_network_logs.json") as f:
        events = json.load(f)
    for e in events:
        db.add(NetworkEvent(**e))
    db.commit()
    print(f"Seeded {len(events)} network events")


def seed_vulnerabilities(db):
    with open(DATA_DIR / "sample_vulnerabilities.json") as f:
        vulns = json.load(f)
    for v in vulns:
        db.add(Vulnerability(**v))
    db.commit()
    print(f"Seeded {len(vulns)} vulnerabilities")


def seed_threat_intel_sql(db):
    with open(DATA_DIR / "sample_threat_intel.json") as f:
        docs = json.load(f)
    for d in docs:
        if not db.query(ThreatIntelDoc).filter(ThreatIntelDoc.title == d["title"]).first():
            db.add(ThreatIntelDoc(title=d["title"], source=d["source"], content=d["content"], tags=d.get("tags", [])))
    db.commit()
    print(f"Seeded {len(docs)} threat intel documents into SQLite")


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_assets(db)
        seed_network_events(db)
        seed_vulnerabilities(db)
        seed_threat_intel_sql(db)
    finally:
        db.close()

    count = ingest_sample_intel()
    print(f"Ingested {count} documents into ChromaDB vector store")
    print("Seeding complete. Start the API and call POST /anomaly/train to train the baseline.")


if __name__ == "__main__":
    main()