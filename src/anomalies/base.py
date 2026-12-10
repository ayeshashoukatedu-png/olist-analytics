from abc import ABC, abstractmethod
from dataclasses import dataclass
import pandas as pd


def assign_severity(normalized_score: float) -> str:
    """Map a non-negative anomaly score magnitude to a severity label."""
    if normalized_score >= 4.0:
        return "critical"
    if normalized_score >= 2.5:
        return "high"
    if normalized_score >= 1.5:
        return "medium"
    return "low"


@dataclass
class AnomalyResult:
    method: str
    scores: pd.Series
    is_anomaly: pd.Series
    severities: pd.Series

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame({
            f"{self.method}_score": self.scores,
            f"{self.method}_is_anomaly": self.is_anomaly,
            f"{self.method}_severity": self.severities,
        })


class AnomalyDetector(ABC):
    name: str = "base"

    @abstractmethod
    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        raise NotImplementedError