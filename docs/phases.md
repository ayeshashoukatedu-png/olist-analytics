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

<!-- BENCHMARK_PLACEHOLDER -->

## Phase 9 — Documentation and GitHub prep

- `README.md` — quickstart, architecture, headline results
- `docs/schema.md`, `docs/decisions.md`, `docs/anomalies.md`, `docs/phases.md`
- `.gitignore` — refuses raw CSVs, DB file, generated reports
- `data/raw/README.md` — checksums and provenance

A stranger can clone the repository, download the Olist CSVs from
Kaggle, run `python run.py`, and get the full report.