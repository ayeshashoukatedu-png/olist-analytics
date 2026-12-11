import numpy as np
import pandas as pd

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class RollingWindowDetector(AnomalyDetector):
    """Rolling-window statistical anomaly detector for *time series*.

    Expects `df` to have a `period` column (e.g., daily 'YYYY-MM-DD' strings)
    and feature columns containing per-period aggregated values. Compares
    each period's value against the mean and std of the *preceding* `window`
    periods (no data leakage).

    Applied at the daily-metric level, not at the order level. The pipeline
    propagates day-level flags to orders that fall on those days.
    """

    name = "rolling_window"

    def __init__(
        self,
        period_col: str = "period",
        window: int = 14,
        threshold: float = 3.0,
        min_window: int = 5,
    ) -> None:
        self.period_col = period_col
        self.window = window
        self.threshold = threshold
        self.min_window = min_window

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        if df.empty or not features or self.period_col not in df.columns:
            zeros = pd.Series(0.0, index=df.index)
            falses = pd.Series(False, index=df.index)
            lows = pd.Series("low", index=df.index)
            return AnomalyResult(self.name, zeros, falses, lows)

        # Aggregate to period level, then compute rolling stats on the aggregate.
        grouped = (
            df.groupby(self.period_col)[features]
            .mean()
            .sort_index()
        )
        period_scores = pd.Series(0.0, index=grouped.index)

        for col in features:
            s = grouped[col]
            baseline_mean = s.shift(1).rolling(self.window, min_periods=self.min_window).mean()
            baseline_std = s.shift(1).rolling(self.window, min_periods=self.min_window).std(ddof=0)
            safe_std = baseline_std.replace(0.0, np.nan)
            z = ((s - baseline_mean) / safe_std).abs().fillna(0.0)
            period_scores = pd.concat([period_scores, z], axis=1).max(axis=1)

        # Map period-level flags back to rows via the period column.
        period_flag = (period_scores >= self.threshold).to_dict()
        period_sev = period_scores.apply(assign_severity).to_dict()

        scores = df[self.period_col].map(period_scores).fillna(0.0)
        is_anom = df[self.period_col].map(period_flag).fillna(False).astype(bool)
        severities = df[self.period_col].map(period_sev).fillna("low")

        return AnomalyResult(self.name, scores, is_anom, severities)