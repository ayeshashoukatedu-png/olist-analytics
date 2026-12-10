import numpy as np
import pandas as pd

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity

_CONSISTENCY_FACTOR = 0.6745


class MADDetector(AnomalyDetector):
    name = "mad"

    def __init__(self, threshold: float = 3.5) -> None:
        self.threshold = threshold

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        medians = X.median(axis=0)
        abs_dev = (X - medians).abs()
        mad = abs_dev.median(axis=0).replace(0.0, np.nan)

        mod_z = (_CONSISTENCY_FACTOR * abs_dev / mad).fillna(0.0)
        max_mod_z = mod_z.max(axis=1)

        is_anom = max_mod_z >= self.threshold
        severities = max_mod_z.apply(assign_severity)

        return AnomalyResult(
            method=self.name,
            scores=max_mod_z,
            is_anomaly=is_anom,
            severities=severities,
        )