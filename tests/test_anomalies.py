import numpy as np
import pandas as pd
import pytest

from src.anomalies.iqr import IQRDetector
from src.anomalies.isolation_forest import IsolationForestDetector
from src.anomalies.lof import LOFDetector
from src.anomalies.mad import MADDetector
from src.anomalies.runner import run_anomaly_suite
from src.anomalies.zscore import ZScoreDetector


@pytest.fixture
def synthetic_features() -> pd.DataFrame:
    """20 normal points + 1 obvious outlier = 21 rows."""
    rng = np.random.default_rng(0)
    normal = rng.normal(loc=50, scale=5, size=(20, 3))
    outlier = np.array([[500.0, 500.0, 500.0]])
    data = np.vstack([normal, outlier])
    return pd.DataFrame(data, columns=["f1", "f2", "f3"])


def test_zscore_flags_obvious_outlier(synthetic_features):
    res = ZScoreDetector().detect(synthetic_features, ["f1", "f2", "f3"])
    assert res.is_anomaly.iloc[-1]
    assert not res.is_anomaly.iloc[:-1].any()


def test_iqr_flags_obvious_outlier(synthetic_features):
    res = IQRDetector().detect(synthetic_features, ["f1", "f2", "f3"])
    assert res.is_anomaly.iloc[-1]


def test_mad_flags_obvious_outlier(synthetic_features):
    res = MADDetector().detect(synthetic_features, ["f1", "f2", "f3"])
    assert res.is_anomaly.iloc[-1]


def test_isolation_forest_returns_result(synthetic_features):
    res = IsolationForestDetector(contamination=0.05, random_state=42).detect(
        synthetic_features, ["f1", "f2", "f3"]
    )
    assert len(res.scores) == len(synthetic_features)
    assert res.is_anomaly.iloc[-1]


def test_lof_returns_result(synthetic_features):
    res = LOFDetector(n_neighbors=10, contamination=0.05).detect(
        synthetic_features, ["f1", "f2", "f3"]
    )
    assert len(res.scores) == len(synthetic_features)
    assert res.is_anomaly.iloc[-1]


def test_runner_consensus_rule_flags_injected_outlier(synthetic_features):
    df = run_anomaly_suite(
        synthetic_features,
        features=["f1", "f2", "f3"],
        output_path=None,
    )
    assert "is_flagged" in df.columns
    assert "anomaly_vote_count" in df.columns
    assert df["is_flagged"].iloc[-1]
    assert df["anomaly_vote_count"].iloc[-1] >= 3