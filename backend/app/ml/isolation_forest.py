"""
Behavioral Anomaly Detection - Isolation Forest model.
Trains on flow-level network features and scores new events.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "src_port", "dst_port", "bytes_sent", "bytes_received",
    "duration", "packet_count",
]


class IsolationForestDetector:
    def __init__(self, contamination: float = 0.08):
        self.contamination = contamination
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=42,
        )
        self.fitted = False

    def _featurize(self, df: pd.DataFrame) -> np.ndarray:
        proto_map = {"TCP": 0, "UDP": 1, "ICMP": 2, "MODBUS": 3, "DNP3": 4, "OTHER": 5}
        X = df[FEATURES].copy()
        return X.values.astype(float)

    def fit(self, df: pd.DataFrame):
        X = self._featurize(df)
        Xs = self.scaler.fit_transform(X)
        self.model.fit(Xs)
        self.fitted = True
        return self

    def score(self, df: pd.DataFrame) -> pd.DataFrame:
        """Returns df with anomaly_score (0-100, higher = more anomalous) and is_anomaly."""
        if not self.fitted:
            self.fit(df)
        X = self._featurize(df)
        Xs = self.scaler.transform(X)
        raw_scores = self.model.decision_function(Xs)  # higher = more normal
        preds = self.model.predict(Xs)  # -1 anomaly, 1 normal

        # normalize decision_function to 0-100 anomaly score (invert so higher = worse)
        smin, smax = raw_scores.min(), raw_scores.max()
        span = (smax - smin) or 1e-9
        normalized = 100 * (1 - (raw_scores - smin) / span)

        out = df.copy()
        out["anomaly_score"] = normalized.round(2)
        out["is_anomaly"] = preds == -1
        out["detection_method"] = "isolation_forest"
        return out