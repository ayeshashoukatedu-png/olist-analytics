from pathlib import Path
import pandas as pd

from src.anomalies.base import AnomalyDetector, assign_severity
from src.anomalies.isolation_forest import IsolationForestDetector
from src.anomalies.iqr import IQRDetector
from src.anomalies.lof import LOFDetector
from src.anomalies.mad import MADDetector
from src.anomalies.pct_change import PctChangeDetector
from src.anomalies.rolling_window import RollingWindowDetector
from src.anomalies.zscore import ZScoreDetector
from src.config import PROCESSED_DATA_DIR

DEFAULT_FEATURES = [
    "item_count", "total_price", "total_freight",
    "total_order_value", "total_paid", "max_installments",
]

CONSENSUS_VOTE_THRESHOLD = 3
MIN_SEVERITY_RANK = 2
_SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}

# Order-level detectors contribute to the consensus vote.
ORDER_LEVEL_DETECTORS = ["zscore", "iqr", "mad", "isolation_forest", "lof"]


def default_detectors() -> list[AnomalyDetector]:
    return [
        ZScoreDetector(),
        IQRDetector(),
        MADDetector(),
        IsolationForestDetector(),
        LOFDetector(),
        RollingWindowDetector(),
        PctChangeDetector(),
    ]


def _flag_consensus(df: pd.DataFrame) -> pd.Series:
    votes_ok = df["anomaly_vote_count"] >= CONSENSUS_VOTE_THRESHOLD
    severity_ok = df["overall_severity"].map(_SEVERITY_RANK).fillna(0) >= MIN_SEVERITY_RANK
    return votes_ok & severity_ok


def _build_anomaly_explanations(df, feature_cols, detector_names):
    numeric = df[feature_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    means = numeric.mean(axis=0)
    stds = numeric.std(axis=0, ddof=0).replace(0.0, 1.0)

    out = {
        "anomaly_id": [], "metric": [], "entity": [], "period": [],
        "actual": [], "expected": [], "method": [], "threshold": [],
        "deviation": [], "explanation": [],
    }
    for idx, row in df.iterrows():
        if not row.get("is_flagged", False):
            for k in out:
                out[k].append(None)
            continue
        deltas = (numeric.loc[idx] - means) / stds
        top_feature = deltas.abs().idxmax()
        top_z = float(deltas.loc[top_feature])
        contributing = [d for d in detector_names if bool(row.get(f"{d}_is_anomaly", False))]
        out["anomaly_id"].append(f"ANOM-{idx:07d}")
        out["metric"].append(top_feature)
        out["entity"].append(str(row.get("order_id", "")))
        out["period"].append(str(row.get("order_purchase_timestamp", "")))
        out["actual"].append(float(numeric.loc[idx, top_feature]))
        out["expected"].append(float(means.loc[top_feature]))
        out["method"].append("+".join(contributing))
        out["threshold"].append(CONSENSUS_VOTE_THRESHOLD)
        out["deviation"].append(round(top_z, 4))
        out["explanation"].append(
            f"{top_feature} deviates {top_z:+.2f} std from the population mean; "
            f"flagged by {len(contributing)} of {len(detector_names)} detectors."
        )
    return pd.DataFrame(out, index=df.index)


def run_anomaly_suite(
    df: pd.DataFrame,
    features: list[str] | None = None,
    detectors: list[AnomalyDetector] | None = None,
    output_path: Path | None = PROCESSED_DATA_DIR / "anomalies.csv",
) -> pd.DataFrame:
    feature_cols = [c for c in (features or DEFAULT_FEATURES) if c in df.columns]
    if not feature_cols:
        raise ValueError("No matching numeric feature columns found for anomaly detection.")

    # Derive a `period` column for time-series detectors from the order timestamp.
    out = df.copy()
    if "order_purchase_timestamp" in out.columns:
        out["period"] = pd.to_datetime(
            out["order_purchase_timestamp"], errors="coerce"
        ).dt.strftime("%Y-%m-%d")
        out["period"] = out["period"].fillna("unknown")
    else:
        out["period"] = "unknown"

    active_detectors = detectors or default_detectors()
    all_detector_names = [d.name for d in active_detectors]

    # Run every detector; store its outputs.
    order_level_flag_cols = []
    order_level_score_cols = []
    for detector in active_detectors:
        res = detector.detect(out, feature_cols)
        frame = res.to_frame()
        for col in frame.columns:
            out[col] = frame[col]
        if detector.name in ORDER_LEVEL_DETECTORS:
            order_level_flag_cols.append(f"{detector.name}_is_anomaly")
            order_level_score_cols.append(f"{detector.name}_score")

    # Consensus vote is computed from ORDER-LEVEL detectors only.
    out["anomaly_vote_count"] = out[order_level_flag_cols].sum(axis=1).astype(int)
    out["consensus_score"] = out[order_level_score_cols].mean(axis=1)
    out["overall_severity"] = out["consensus_score"].apply(assign_severity)
    out["is_flagged"] = _flag_consensus(out)

    # Temporal flags are a separate signal — not part of the vote.
    temporal_flag_cols = [
        f"{d}_is_anomaly" for d in all_detector_names if d not in ORDER_LEVEL_DETECTORS
    ]
    out["temporal_anomaly_flag"] = (
        out[temporal_flag_cols].any(axis=1) if temporal_flag_cols
        else pd.Series(False, index=out.index)
    )

    explanations = _build_anomaly_explanations(
        out, feature_cols, [d for d in all_detector_names if d in ORDER_LEVEL_DETECTORS]
    )
    for col in explanations.columns:
        out[col] = explanations[col]

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(output_path, index=False)

    return out