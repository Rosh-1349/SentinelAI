"""
Behavioral Anomaly Detection Agent - API endpoints.
Handles baseline training, scoring of new network events, and event history.
"""
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import NetworkEvent, Asset
from app.schemas import NetworkEventIn, NetworkEventOut
from app.agents.anomaly_agent import _iforest, _autoencoder, ensure_baseline
from app.ml.risk_scoring import compute_event_risk
from app.utils.logger import get_logger

router = APIRouter(prefix="/anomaly", tags=["Behavioral Anomaly Detection"])
log = get_logger("anomaly")


@router.post("/train")
def train_baseline(db: Session = Depends(get_db)):
    """Trains Isolation Forest + Autoencoder on all currently stored events."""
    events = db.query(NetworkEvent).all()
    if len(events) < 10:
        raise HTTPException(400, "Need at least 10 events to train a baseline. Seed sample data first.")

    df = pd.DataFrame([{
        "src_port": e.src_port, "dst_port": e.dst_port, "bytes_sent": e.bytes_sent,
        "bytes_received": e.bytes_received, "duration": e.duration, "packet_count": e.packet_count,
    } for e in events])

    _iforest.fit(df)
    _autoencoder.fit(df)
    global_baseline_flag = True
    ensure_baseline(df)

    return {"status": "trained", "samples": len(events)}


@router.post("/score", response_model=NetworkEventOut)
def score_event(event: NetworkEventIn, db: Session = Depends(get_db)):
    """Scores a single incoming network event and persists it."""
    df = pd.DataFrame([event.model_dump()])

    if not _iforest.fitted:
        # bootstrap on the fly with whatever history exists, else self-fit on this one point
        history = db.query(NetworkEvent).limit(200).all()
        if len(history) >= 10:
            hist_df = pd.DataFrame([{
                "src_port": e.src_port, "dst_port": e.dst_port, "bytes_sent": e.bytes_sent,
                "bytes_received": e.bytes_received, "duration": e.duration, "packet_count": e.packet_count,
            } for e in history])
            _iforest.fit(hist_df)
            _autoencoder.fit(hist_df)
        else:
            _iforest.fit(df)
            _autoencoder.fit(df)

    if_scored = _iforest.score(df)
    ae_scored = _autoencoder.score(df)

    asset = db.query(Asset).filter(Asset.asset_id == event.asset_id).first()
    criticality = asset.criticality if asset else 0.5

    fused_risk = compute_event_risk(
        anomaly_score=float(if_scored["anomaly_score"].iloc[0]),
        ae_score=float(ae_scored["ae_score"].iloc[0]),
        asset_criticality=criticality,
    )
    is_anomaly = bool(if_scored["is_anomaly"].iloc[0] or ae_scored["ae_is_anomaly"].iloc[0])

    db_event = NetworkEvent(
        **event.model_dump(),
        anomaly_score=fused_risk,
        is_anomaly=is_anomaly,
        detection_method="isolation_forest+autoencoder",
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    log.info(f"Scored event {db_event.id}: risk={fused_risk} anomaly={is_anomaly}")
    return db_event


@router.get("/events", response_model=List[NetworkEventOut])
def list_events(limit: int = 100, anomalies_only: bool = False, db: Session = Depends(get_db)):
    q = db.query(NetworkEvent)
    if anomalies_only:
        q = q.filter(NetworkEvent.is_anomaly == True)  # noqa: E712
    return q.order_by(NetworkEvent.timestamp.desc()).limit(limit).all()


@router.get("/events/{event_id}", response_model=NetworkEventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(NetworkEvent).filter(NetworkEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    return event