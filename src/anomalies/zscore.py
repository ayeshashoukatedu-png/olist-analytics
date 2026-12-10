import numpy as np
import pandas as pd

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class ZScoreDetector(AnomalyDetector):
    name = "zscore"

    def __init__(self, threshold: float = 3.0) -> None:
        self.threshold = threshold

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        means = X.mean(axis=0)
        stds = X.std(axis=0, ddof=0).replace(0.0, np.nan)
        z_mat = ((X - means) / stds).fillna(0.0).abs()
        max_z = z_mat.max(axis=1)

        is_anom = max_z >= self.threshold
        severities = max_z.apply(assign_severity)
        return AnomalyResult(
            method=self.name,
            scores=max_z,
            is_anomaly=is_anom,
            severities=severities,
        )