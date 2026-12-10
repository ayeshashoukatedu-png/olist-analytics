import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class IsolationForestDetector(AnomalyDetector):
    name = "isolation_forest"

    def __init__(self, contamination: float = 0.05, random_state: int = 42) -> None:
        self.contamination = contamination
        self.random_state = random_state

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        if len(X) < 2:
            zeros = pd.Series(0.0, index=df.index)
            falses = pd.Series(False, index=df.index)
            lows = pd.Series("low", index=df.index)
            return AnomalyResult(self.name, zeros, falses, lows)

        model = IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
        )
        preds = model.fit_predict(X)
        # decision_function > 0 is normal; < 0 is anomalous
        normality = pd.Series(model.decision_function(X), index=df.index)
        anomaly_score = (-normality).clip(lower=0.0) * 10.0

        is_anom = pd.Series(preds == -1, index=df.index)
        severities = anomaly_score.apply(assign_severity)

        return AnomalyResult(
            method=self.name,
            scores=anomaly_score,
            is_anomaly=is_anom,
            severities=severities,
        )