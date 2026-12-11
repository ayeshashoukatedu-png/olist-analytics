# Phase 6 — Anomaly Detection

Five methods run on order-level features (`item_count`, `total_price`,
`total_freight`, `total_order_value`, `total_paid`, `max_installments`) for
every one of the 99,441 orders in the Olist dataset.

## Methods

| Detector | Signal | Threshold / hyperparameter | `name` |
|---|---|---|---|
| Z-score | max abs z across features | `threshold=3.0` | `zscore` |
| IQR | distance outside 1.5×IQR fences | `multiplier=1.5` | `iqr` |
| MAD | modified z-score (0.6745 consistency) | `threshold=3.5` | `mad` |
| Rolling window | deviation from trailing mean, no leakage | `window=30, threshold=3.0, min_window=7` | `rolling_window` |
| Percentage change | pct move from trailing baseline | `window=7, threshold_pct=50, min_window=3` | `pct_change` |
| IsolationForest | 100 trees, contamination 5% | `contamination=0.05, random_state=42` | `isolation_forest` |
| LOF | local density deviation, 50 neighbours | `n_neighbors=50, contamination=0.05` | `lof` |

## Consensus rule

An order is `is_flagged = True` when **both**:

1. `anomaly_vote_count >= 3` — at least three of the **seven** detectors flag it
2. `overall_severity != "low"` — consensus score is at least medium

Constants live in `src/anomalies/runner.py`:

```python
CONSENSUS_VOTE_THRESHOLD = 3
MIN_SEVERITY_RANK = 2   # 1=low, 2=medium, 3=high, 4=critical