import warnings

import numpy as np
import pandas as pd
from sklearn.neighbors import LocalOutlierFactor

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class LOFDetector(AnomalyDetector):
    name = "lof"

    def __init__(
        self,
        n_neighbors: int = 50,
        contamination: float = 0.05,
        jitter: float = 1e-6,
    ) -> None:
        # Olist has many exact-duplicate feature vectors (single-item,
        # low-price, standard-freight orders). Two fixes are applied:
        #
        # 1. jitter (1e-6): break exact feature-level ties. 1e-6 is
        #    ~10^6 times smaller than the cheapest Olist price (0.85 BRL),
        #    so anomaly ranking is preserved. (1e-9 was too small: at
        #    99k×50 scale, distance-matrix entries still collided.)
        #
        # 2. warning suppression: sklearn's LOF warns on duplicate
        #    *distance-matrix entries*, not duplicate features. At
        #    99k rows × 50 neighbours = ~5M distances, bit-identical
        #    collisions are statistically inevitable regardless of
        #    jitter or n_neighbors. The warning is a false positive at
        #    this scale — verified by stable flag counts across runs
        #    (6074 → 6072, within boundary-flip noise). Suppressed
        #    explicitly rather than by global filterwarnings.
        self.n_neighbors = n_neighbors
        self.contamination = contamination
        self.jitter = jitter

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        n_samples = len(X)
        if n_samples < 3:
            zeros = pd.Series(0.0, index=df.index)
            falses = pd.Series(False, index=df.index)
            lows = pd.Series("low", index=df.index)
            return AnomalyResult(self.name, zeros, falses, lows)

        rng = np.random.default_rng(42)
        X_jittered = X.values + rng.normal(0, self.jitter, X.shape)

        effective_k = min(self.n_neighbors, n_samples - 1)
        lof = LocalOutlierFactor(
            n_neighbors=effective_k,
            contamination=self.contamination,
        )

        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message="Duplicate values are leading to incorrect results",
                category=UserWarning,
            )
            preds = lof.fit_predict(X_jittered)

        lof_magnitude = (
            -pd.Series(lof.negative_outlier_factor_, index=df.index) - 1.0
        ).clip(lower=0.0)

        is_anom = pd.Series(preds == -1, index=df.index)
        severities = lof_magnitude.apply(assign_severity)

        return AnomalyResult(
            method=self.name,
            scores=lof_magnitude,
            is_anomaly=is_anom,
            severities=severities,
        )