import numpy as np
import pandas as pd

from src.anomalies.base import AnomalyDetector, AnomalyResult, assign_severity


class PctChangeDetector(AnomalyDetector):
    """Percentage-change / trend detector for *time series*.

    Flags periods where a metric moved by more than `threshold_pct` percent
    from the trailing `window`-period mean. Both upward and downward moves
    are flagged — a revenue collapse is as operationally interesting as a
    spike.

    Percent changes are capped at `cap_pct` (default 200%) before mapping
    to severity, so that a 1,000% jump doesn't single-handedly push an
    otherwise-normal row into 'critical'.
    """

    name = "pct_change"

    def __init__(
        self,
        period_col: str = "period",
        window: int = 7,
        threshold_pct: float = 60.0,
        min_window: int = 3,
        cap_pct: float = 200.0,
    ) -> None:
        self.period_col = period_col
        self.window = window
        self.threshold_pct = threshold_pct
        self.min_window = min_window
        self.cap_pct = cap_pct

    def detect(self, df: pd.DataFrame, features: list[str]) -> AnomalyResult:
        if df.empty or not features or self.period_col not in df.columns:
            zeros = pd.Series(0.0, index=df.index)
            falses = pd.Series(False, index=df.index)
            lows = pd.Series("low", index=df.index)
            return AnomalyResult(self.name, zeros, falses, lows)

        grouped = df.groupby(self.period_col)[features].mean().sort_index()
        period_scores = pd.Series(0.0, index=grouped.index)

        for col in features:
            s = grouped[col]
            baseline = s.shift(1).rolling(self.window, min_periods=self.min_window).mean()
            safe_baseline = baseline.replace(0.0, np.nan)
            pct = ((s - safe_baseline) / safe_baseline).abs() * 100.0
            pct = pct.clip(upper=self.cap_pct).fillna(0.0)
            period_scores = pd.concat([period_scores, pct], axis=1).max(axis=1)

        period_flag = (period_scores >= self.threshold_pct).to_dict()
        # Severity: /50 so 60% -> 1.2 (low), 200% -> 4.0 (critical)
        period_sev = (period_scores / 50.0).apply(assign_severity).to_dict()

        scores = df[self.period_col].map(period_scores).fillna(0.0)
        is_anom = df[self.period_col].map(period_flag).fillna(False).astype(bool)
        severities = df[self.period_col].map(period_sev).fillna("low")

        return AnomalyResult(self.name, scores, is_anom, severities)