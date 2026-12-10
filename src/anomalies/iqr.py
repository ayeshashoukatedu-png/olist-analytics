import numpy as np
import pandas as pd

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class IQRDetector(AnomalyDetector):
    name = "iqr"

    def __init__(self, multiplier: float = 1.5) -> None:
        self.multiplier = multiplier

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        q1 = X.quantile(0.25, axis=0)
        q3 = X.quantile(0.75, axis=0)
        iqr = (q3 - q1).replace(0.0, np.nan)

        lower = q1 - self.multiplier * iqr
        upper = q3 + self.multiplier * iqr

        below = ((lower - X) / iqr).clip(lower=0.0).fillna(0.0)
        above = ((X - upper) / iqr).clip(lower=0.0).fillna(0.0)
        ext = pd.concat([below, above], axis=1)
        # Scale excess IQR distance roughly onto severity thresholds
        raw_excess = pd.DataFrame(index=df.index)
        for col in features:
            low_exc = ((lower[col] - X[col]) / iqr[col]).clip(lower=0.0).fillna(0.0) if pd.notna(iqr[col]) else pd.Series(0.0, index=df.index)
            high_exc = ((X[col] - upper[col]) / iqr[col]).clip(lower=0.0).fillna(0.0) if pd.notna(iqr[col]) else pd.Series(0.0, index=df.index)
            raw_excess[col] = np.maximum(low_exc, high_exc)

        _ = ext
        max_exc = raw_excess.max(axis=1)
        is_anom = max_exc > 0.0
        scaled_for_severity = max_exc * 2.0
        severities = scaled_for_severity.apply(assign_severity)

        return AnomalyResult(
            method=self.name,
            scores=max_exc,
            is_anomaly=is_anom,
            severities=severities,
        )