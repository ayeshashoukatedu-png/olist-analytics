from pathlib import Path
import pandas as pd

from src.anomalies.base import AnomalyDetector, assign_severity
from src.anomalies.isolation_forest import IsolationForestDetector
from src.anomalies.iqr import IQRDetector
from src.anomalies.lof import LOFDetector
from src.anomalies.mad import MADDetector
from src.anomalies.zscore import ZScoreDetector
from src.config import PROCESSED_DATA_DIR

DEFAULT_FEATURES = [
    "item_count",
    "total_price",
    "total_freight",
    "total_order_value",
    "total_paid",
    "max_installments",
]

# Phase 6 consensus rule.
# A single detector flagging an order is noise: each method individually uses
# ~5% contamination, but with 5 independent methods a naive "any" rule flagged
# 26.4% of real Olist orders (26,212 / 99,441 on first full run 2026-12-11).
# Two requirements must both hold for an order to be flagged:
#   1. At least 2 of the 5 methods agree (CONSENSUS_VOTE_THRESHOLD).
#   2. Consensus score maps to at least "medium" severity (MIN_SEVERITY_RANK).
CONSENSUS_VOTE_THRESHOLD = 3
MIN_SEVERITY_RANK = 2  # 1=low, 2=medium, 3=high, 4=critical

_SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}


def default_detectors() -> list[AnomalyDetector]:
    return [
        ZScoreDetector(),
        IQRDetector(),
        MADDetector(),
        IsolationForestDetector(),
        LOFDetector(),
    ]


def _flag_consensus(df: pd.DataFrame) -> pd.Series:
    """Boolean Series: True where the order meets the Phase 6 consensus rule."""
    votes_ok = df["anomaly_vote_count"] >= CONSENSUS_VOTE_THRESHOLD
    severity_ok = (
        df["overall_severity"].map(_SEVERITY_RANK).fillna(0) >= MIN_SEVERITY_RANK
    )
    return votes_ok & severity_ok


def run_anomaly_suite(
    df: pd.DataFrame,
    features: list[str] | None = None,
    detectors: list[AnomalyDetector] | None = None,
    output_path: Path | None = PROCESSED_DATA_DIR / "anomalies.csv",
) -> pd.DataFrame:
    feature_cols = [c for c in (features or DEFAULT_FEATURES) if c in df.columns]
    if not feature_cols:
        raise ValueError("No matching numeric feature columns found for anomaly detection.")

    active_detectors = detectors or default_detectors()
    out = df.copy()
    flag_cols: list[str] = []
    score_cols: list[str] = []

    for detector in active_detectors:
        res = detector.detect(out, feature_cols)
        frame = res.to_frame()
        for col in frame.columns:
            out[col] = frame[col]
        flag_cols.append(f"{detector.name}_is_anomaly")
        score_cols.append(f"{detector.name}_score")

    out["anomaly_vote_count"] = out[flag_cols].sum(axis=1).astype(int)
    out["consensus_score"] = out[score_cols].mean(axis=1)
    out["overall_severity"] = out["consensus_score"].apply(assign_severity)
    out["is_flagged"] = _flag_consensus(out)

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(output_path, index=False)

    return out