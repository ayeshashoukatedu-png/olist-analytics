# What each phase delivered

## Phase 1 — Dataset selection (done)

Nine Olist CSVs identified and downloaded. Provenance and checksums in
`data/raw/README.md`.

## Phase 2 — Inspection and schema

Profiled all nine files. Findings:
- 99,441 customers, 32,951 products, 99,441 orders, 112,650 line items,
  1,000,163 geolocation rows, 71 translations (2 categories untranslated).
- `customer_zip_code_prefix` must be TEXT (leading zeros on 24.1% of rows).
- `product_category_name` cannot be an FK on `products` because 2 of 73
  categories have no translation row.
- `order_reviews.review_id` is not unique — PK is `(review_id, order_id)`.

Deliverable: `sql/schema.sql`, `docs/schema.md`.

## Phase 3 — Database and ingestion

`python run.py` builds `data/olist.db` from the nine CSVs in
FK-dependency order. After load, `PRAGMA foreign_key_check` reports zero
violations. Column affinity is enforced at insert time (all string
columns bound as `str`, not re-inferred).

Real-data results (2026-12-11):

| Table | Rows |
|---|---|
| customers | 99,441 |
| geolocation | 1,000,163 |
| product_category_translation | 71 |
| products | 32,951 |
| sellers | 3,095 |
| orders | 99,441 |
| order_items | 112,650 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| **total** | **1,550,922** |

## Phase 4 — SQL analytics

16 queries in `sql/queries/`. Full list in `sql/queries/` — each file
contains its own purpose, assumptions, and validation note.

Top output (2026-12-11):

| Category (English) | Items sold | Total revenue |
|---|---|---|
| health_beauty | 9,670 | R$ 1,258,681.34 |
| watches_gifts | 5,991 | R$ 1,205,005.68 |
| bed_bath_table | 11,115 | R$ 1,036,988.68 |
| sports_leisure | 8,641 | R$ 988,048.97 |
| computers_accessories | 7,827 | R$ 911,954.32 |

Query 16 (`16_untranslated_categories.sql`) identifies the two categories
in `products` that have no English translation — this is the answer to
the open Phase 1 question. Both are recorded in `docs/decisions.md`.

## Phase 5 — Python processing

`src/cleaning.py` handles timestamp parsing, text normalization, and
`total_item_value` derivation. `src/quality.py` runs five audits per
execution. Every decision is logged in `docs/decisions.md`. **No rows
are dropped.** Quality audit results from the 2026-12-11 run:

| Check | Result |
|---|---|
| orders exact duplicates | 0 |
| order_items exact duplicates | 0 |
| order_payments exact duplicates | 0 |
| null PKs | 0 (all tables) |
| prices < 0 | 0 |
| deliveries before purchases | 0 |
| rows dropped | 0 |

## Phase 6 — Anomaly detection

Five detectors (`zscore`, `iqr`, `mad`, `isolation_forest`, `lof`)
produce per-detector scores and a consensus flag. Consensus rule:
`vote >= 3 AND severity >= medium`.

Observed on 99,441 orders (2026-12-11): **6,072 flagged (6.11%)**.

Full method table, vote distribution, and known limitations in
`docs/anomalies.md`.

## Phase 7 — Reporting

Every run produces:
- 16 analytics CSVs in `reports/csv/`
- 1 flagged-anomalies CSV
- 1 Excel workbook (`reports/olist_analytics.xlsx`)
- 9 figures in `reports/figures/`
- 1 PDF report (`reports/Olist_Report.pdf`)

## Phase 8 — Testing and optimization

**20 pytest tests** — all passing. Coverage:

| File | Tests |
|---|---|
| `test_ingest.py` | 4 — leading zeros, FK integrity, idempotent refusal, force rebuild |
| `test_cleaning.py` | 4 — timestamp parsing, status normalization, derived columns, feature build |
| `test_anomalies.py` | 6 — one per detector + runner consensus rule |
| `test_reporting.py` | 4 — CSV, Excel, charts, PDF |
| `test_pipeline.py` | 1 — end-to-end on tiny fixtures |
| `test_analytics.py` | 1 — every query executes on populated DB |

**11 performance indexes** in `sql/indexes.sql`, applied to
`data/olist.db` on each run.

Per-query benchmark (`python scripts/benchmark_queries.py`):

| Query | ms | Status |
|---|---|---|
| 01_revenue_by_month | 3,116.18 | ok |
| 02_top_categories | 993.96 | ok |
| 03_delivery_lateness | 192.37 | ok |
| 04_payment_methods_breakdown | 378.81 | ok |
| 05_review_scores_by_delivery | 2,366.15 | ok |
| 06_top_sellers_by_revenue | 310.28 | ok |
| 07_state_order_distribution | 9,743.55 | ok |
| 08_freight_to_price_ratio | 1,006.71 | ok |
| 09_order_payment_mismatch | 2,718.14 | ok |
| 10_multi_item_orders | 118.19 | ok |
| 11_installment_distribution | 53.36 | ok |
| 12_seller_fulfillment_speed | 3,315.01 | ok |
| 13_repeat_customers | 6,647.16 | ok |
| 14_daily_order_volume | 131.25 | ok |
| 15_cohort_retention | 5,617.77 | ok |
| 16_untranslated_categories | 21.31 | ok |
| 17_monthly_growth_and_running_total | 1,732.71 | ok |
| 18_top_products_per_category | 1,053.44 | ok |
| 19_customer_order_sequence | 1,794.84 | ok |
| 20_order_value_percentile | 3,964.09 | ok |
| **total** | **45,275.29** | **all ok** |

Slowest 3:
1. `07_state_order_distribution` — 9.7 s
2. `13_repeat_customers` — 6.6 s
3. `15_cohort_retention` — 5.6 s

All queries execute successfully against the real 1.55M-row database
with the 11 indexes in `sql/indexes.sql` applied.