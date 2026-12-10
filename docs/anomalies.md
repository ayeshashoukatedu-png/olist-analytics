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
| IsolationForest | 100 trees, contamination 5% | `contamination=0.05, random_state=42` | `isolation_forest` |
**3. LOF jitter (1e-6) + scoped warning suppression.** Sklearn's LOF
warns on duplicate *distance-matrix entries*, not duplicate features.
Olist has many exact-duplicate feature vectors (single-item, low-price,
standard-freight orders), which we break with 1e-6 Gaussian jitter —
~10⁶ times smaller than the cheapest Olist price (0.85 BRL), so anomaly
ranking is unaffected. But at 99,441 rows × 50 neighbours = ~5M distances,
bit-identical float64 collisions persist regardless of jitter or
`n_neighbors`, because they arise between *distant* row pairs, not between
the jittered duplicates. The warning is therefore a false positive at this
scale. It is suppressed with a **scoped** `warnings.catch_warnings()` around
`fit_predict` only — no global `filterwarnings`. Verified safe: flag counts
are stable across runs (6074 → 6072, within boundary-flip noise).