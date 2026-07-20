"""
Behavioral Anomaly Detection Agent (LangGraph node)
Fuses Isolation Forest + Autoencoder signals for a single network event.
"""
import pandas as pd
from app.agents.state import SentinelState
from app.ml.isolation_forest import IsolationForestDetector
from app.ml.autoencoder import NumpyAutoencoder

# module-level cached models trained on baseline traffic; retrained via /anomaly/train
_iforest = IsolationForestDetector()
_autoencoder = NumpyAutoencoder()
_baseline_fitted = False


def ensure_baseline(baseline_df: pd.DataFrame):
    global _baseline_fitted
    if not _baseline_fitted and len(baseline_df) >= 10:
        _iforest.fit(baseline_df)
        _autoencoder.fit(baseline_df)
        _baseline_fitted = True


def anomaly_node(state: SentinelState) -> SentinelState:
    event = state["event"]
    df = pd.DataFrame([event])

    if_scored = _iforest.score(df)
    ae_scored = _autoencoder.score(df)

    result = {
        "isolation_forest_score": float(if_scored["anomaly_score"].iloc[0]),
        "isolation_forest_flag": bool(if_scored["is_anomaly"].iloc[0]),
        "autoencoder_score": float(ae_scored["ae_score"].iloc[0]),
        "autoencoder_flag": bool(ae_scored["ae_is_anomaly"].iloc[0]),
    }
    result["fused_score"] = round(
        0.55 * result["isolation_forest_score"] + 0.45 * result["autoencoder_score"], 2
    )
    result["is_anomaly"] = result["isolation_forest_flag"] or result["autoencoder_flag"]

    log = state.get("log", [])
    log.append(f"[AnomalyAgent] fused_score={result['fused_score']} anomaly={result['is_anomaly']}")

    return {**state, "anomaly_result": result, "log": log}