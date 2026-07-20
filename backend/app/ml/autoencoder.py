"""
Behavioral Anomaly Detection - Autoencoder model.

Implemented as a small dependency-free NumPy neural network (encoder/decoder
with one hidden layer) trained via mini-batch gradient descent. This avoids
requiring PyTorch/TensorFlow in the container while still giving a genuine
reconstruction-error based anomaly signal that complements Isolation Forest.
"""
import numpy as np
import pandas as pd

FEATURES = [
    "src_port", "dst_port", "bytes_sent", "bytes_received",
    "duration", "packet_count",
]


def _sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


class NumpyAutoencoder:
    def __init__(self, input_dim: int = 6, hidden_dim: int = 3, lr: float = 0.05, epochs: int = 300, seed: int = 42):
        rng = np.random.default_rng(seed)
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.lr = lr
        self.epochs = epochs
        self.W1 = rng.normal(0, 0.3, (input_dim, hidden_dim))
        self.b1 = np.zeros(hidden_dim)
        self.W2 = rng.normal(0, 0.3, (hidden_dim, input_dim))
        self.b2 = np.zeros(input_dim)
        self.mean = None
        self.std = None
        self.fitted = False
        self.threshold = None

    def _normalize(self, X):
        return (X - self.mean) / self.std

    def _forward(self, X):
        h = _sigmoid(X @ self.W1 + self.b1)
        out = h @ self.W2 + self.b2
        return h, out

    def fit(self, df: pd.DataFrame):
        X = df[FEATURES].values.astype(float)
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0) + 1e-6
        Xn = self._normalize(X)

        n = Xn.shape[0]
        batch_size = max(8, n // 10)

        for epoch in range(self.epochs):
            idx = np.random.permutation(n)
            for start in range(0, n, batch_size):
                bidx = idx[start:start + batch_size]
                xb = Xn[bidx]
                h, out = self._forward(xb)
                error = out - xb
                dW2 = h.T @ error / len(xb)
                db2 = error.mean(axis=0)
                dh = error @ self.W2.T
                dh_raw = dh * h * (1 - h)
                dW1 = xb.T @ dh_raw / len(xb)
                db1 = dh_raw.mean(axis=0)

                self.W2 -= self.lr * dW2
                self.b2 -= self.lr * db2
                self.W1 -= self.lr * dW1
                self.b1 -= self.lr * db1

        _, recon = self._forward(Xn)
        recon_error = np.mean((Xn - recon) ** 2, axis=1)
        self.threshold = np.percentile(recon_error, 92)
        self.fitted = True
        return self

    def score(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self.fitted:
            self.fit(df)
        X = df[FEATURES].values.astype(float)
        Xn = self._normalize(X)
        _, recon = self._forward(Xn)
        recon_error = np.mean((Xn - recon) ** 2, axis=1)

        emin, emax = recon_error.min(), recon_error.max()
        span = (emax - emin) or 1e-9
        normalized = 100 * (recon_error - emin) / span

        out = df.copy()
        out["ae_score"] = normalized.round(2)
        out["ae_is_anomaly"] = recon_error > self.threshold
        return out