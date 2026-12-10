# Phase 5 — Cleaning, Quality, and Design Decisions

Every decision made on the Olist data, in the order the pipeline encounters
it, with the reason and the evidence. Nothing is dropped silently.

## Ingest (Phase 3)

### All columns read as strings

`pd.read_csv(..., dtype=str, keep_default_na=False, na_values=[""])`.
Reason: `customer_zip_code_prefix` and `seller_zip_code_prefix` have
leading zeros (`01003`). With pandas defaults they become integers
(`1003`) and joins to `geolocation` fail silently for ~24% of customers.
Evidence: Phase 2 profiling, `docs/phases.md`. Test: `test_leading_zeros_survive`.

### Insert via `executemany`, not `to_sql`

`_insert_dataframe` in `src/ingest.py` binds Python `str` directly to
SQLite. Reason: pandas 3.0's `to_sql` re-infers types from a
`StringDtype` column even when the source dtype is `str`, which
re-introduces the leading-zero bug at the SQLite layer. Test:
`test_leading_zeros_survive`.

### `products → product_category_translation` foreign key dropped

`schema.sql` does **not** declare `product_category_name` as an FK on
`products`. Reason: Olist's `products.csv` contains 73 distinct category
names, but `product_category_translation.csv` only has 71 rows. Two
categories have no English translation. With the FK enforced, ingest
fails on `sqlite3.IntegrityError` at the `products` table. That's a
correct failure — the data does violate the constraint — but the right
response is to *record* the finding and *continue*, not to fail.

Finding is tracked by `sql/queries/16_untranslated_categories.sql` (2 rows
expected). Query 02 and 08 use `LEFT JOIN ... COALESCE` to fall back to
the Portuguese category name (and `'uncategorized'` for a NULL category),
so no revenue is silently attributed to an "Unknown" bucket.

## Cleaning (Phase 5)

### Timestamps parsed to `datetime64`, invalid → `NaT`, rows kept

`clean_orders` casts all five timestamp columns. Reason: `errors="coerce"`
is safer than `errors="raise"` on this data — 160 rows have a NULL
`order_approved_at`, 1,783 a NULL `order_delivered_carrier_date`, 2,965
a NULL `order_delivered_customer_date`. Raising would drop 3,000+ orders
over a field the pipeline doesn't need for feature engineering.

### `order_status` lowercased and stripped

Both `clean_orders` and `clean_payments` apply `.strip().lower()` to
label columns. Reason: hardcoded category values in queries (`'delivered'`,
`'canceled'`) must match exactly. If a future Olist release adds trailing
whitespace, this normalizes it without changing column values.

### `total_item_value` = `price + freight_value`, derived in `order_items`

Per-line total, not per-order. Reason: one order can have multiple items;
freight is charged per item line in Olist. Summing across `order_items`
in `build_order_feature_table` produces the order-level total the
anomaly detector needs.

### `order_metrics.delivery_days` = delivered − purchase, in days

Only computed when both endpoints are non-NULL. Negative values are not
currently filtered because the audit shows `inverted_count: 0` on real
Olist data. If a future dataset produces negatives, `check_timestamp_order`
will report them and they will surface, not disappear.

## Quality audits (Phase 5)

Every run records:

| Check | What it proves |
|---|---|
| `audit_dataframe(orders)` | 0 duplicate PKs, 0 null PKs |
| `audit_dataframe(order_items)` | 0 duplicate composite PKs |
| `audit_dataframe(order_payments)` | 0 duplicate composite PKs |
| `check_numeric_bounds(price, min=0)` | 0 negative prices |
| `check_timestamp_order(purchase, delivered)` | 0 deliveries before purchases |

Real-data results (2026-12-11): all checks pass. Reports live in
`reports/olist_analytics.xlsx` and are printed as part of the JSON summary.

## What was dropped, and why

**Nothing.** No rows are dropped, no columns are dropped. Invalid values
are coerced to `NaN` / `NaT` with `errors="coerce"` and stay visible in
the audit reports. The only structural change is that
`products.product_category_name` is not FK-constrained — but the
untranslated categories are visible in query 16 and fall back correctly
in queries 02 and 08.

## Open questions from earlier phases

- **71 vs 73 categories**: resolved. Two missing translations, exact
  names recorded by query 16 on first real run. Not a data error; a
  translation-file gap.
- **"Santa Maria" / "Bonito" duplicate city names in multiple states**:
  resolved by Phase 2 finding. All city-level queries group by
  `(state, city)`, never city alone.
- **93.7% of customers with only one `customer_unique_id`**: repeat-
  customer analysis in query 13 rests on the 3.12% multi-order base.
  Reported as such; no extrapolation.