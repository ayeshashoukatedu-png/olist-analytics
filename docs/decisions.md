## Missing-value decisions (per column)

Every column that contains NULLs or empty strings in the real Olist data.
Each decision is deliberate. Nothing was replaced or dropped silently.

### `orders` table

| Column | NULLs | Decision | Reason |
|---|---|---|---|
| `order_approved_at` | 160 | Retained as NULL | Order never reached payment approval — normal for `created`/`canceled` status. Not used by any feature or query directly. |
| `order_delivered_carrier_date` | 1,783 | Retained as NULL | Order never shipped — `canceled` / `unavailable` orders. Meaningful absence, not a data error. |
| `order_delivered_customer_date` | 2,965 | Retained as NULL | Order never delivered. `delivery_days` is left as NaN in `order_metrics.csv`. Every delivery-time query filters `WHERE order_delivered_customer_date IS NOT NULL`. |

### `products` table

| Column | NULLs | Decision | Reason |
|---|---|---|---|
| `product_category_name` | 610 | Retained as NULL | Product genuinely uncategorized in the source. Queries 02 and 08 use `COALESCE(..., 'uncategorized')`, so NULL categories appear as `'uncategorized'` — visible, not dropped. |
| `product_name_lenght` and others | 0 | — | No NULLs in real data. |

### `order_reviews` table

| Column | NULLs | Decision | Reason |
|---|---|---|---|
| `review_comment_title` | 87,656 | Retained as NULL | No comment left. Absence is meaningful (a review with no title is not a broken review). Not dropped. |
| `review_comment_message` | 58,247 | Retained as NULL | Same as above. |

### `order_items` and `order_payments` tables

| Table | NULLs | Decision | Reason |
|---|---|---|---|
| `order_items` | 0 | — | Every row complete. |
| `order_payments` | 0 | — | Every row complete. |

### `customers` and `sellers` tables

| Table | NULLs | Decision | Reason |
|---|---|---|---|
| `customers` | 0 | — | Every row complete. |
| `sellers` | 0 | — | Every row complete. |

### Duplicate rows

Zero duplicate rows in any table (verified by `audit_dataframe` on every run).
Composite primary keys (`order_items`, `order_payments`, `order_reviews`)
were chosen precisely because single-column IDs are non-unique in the source.

### Rule applied

No row, column, or value is deleted, replaced with an average/median, or
otherwise altered during cleaning. The only transformations are:
1. Type coercion with `errors="coerce"` (visible in `order_metrics.csv` as NaN).
2. Column addition (derived `delivery_days`, `total_item_value`).
3. Text normalization (`.strip().lower()` on `order_status`, `payment_type`).

Every value in `data/processed/*.csv` traces back to a row in `data/raw/*.csv`.
## SQL features from spec §4

The spec requires the queries to demonstrate: INNER JOIN, LEFT JOIN,
multiple-table JOINs, GROUP BY, HAVING, CTEs, recursive CTEs where
genuinely useful, window functions (ROW_NUMBER, RANK, DENSE_RANK, LAG,
LEAD, PARTITION BY, running totals, moving averages), subqueries, and
CASE statements.

| Feature | Where demonstrated |
|---|---|
| INNER JOIN | 01, 02, 05, 06, 07, 08, 09, 12, 13, 15, 16 |
| LEFT JOIN | 02, 07, 08, 09, 13, 16 |
| CTE (WITH) | 02, 08, 09, 15, 17, 18, 19, 20 |
| GROUP BY | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20 |
| HAVING | 08, 12, 20 |
| Subquery | 09, 10, 13, 15, 20 |
| CASE | 03, 05, 08, 12, 14 |
| ROW_NUMBER | 18, 19, 20 |
| RANK | 18 |
| DENSE_RANK | 18 |
| LAG | 17, 19 |
| LEAD | 19 |
| PARTITION BY | 18, 19, 20 |
| Running total (SUM OVER) | 17 |
| Moving average (AVG OVER) | 17 |
| PERCENT_RANK | 20 |
| NTILE | 20 |
| **Recursive CTE** | **Not implemented — see below** |

### Why no recursive CTE

The spec says "recursive CTEs where genuinely useful." The Olist dataset
has no hierarchical structure — no org chart, no category tree, no
bill-of-materials. There is no genuine recursive relationship to traverse.

Writing a recursive CTE here would be a contrived exercise that adds
no analytical value, which violates spec §14 ("Do not use meaningless
SQL queries just to increase query count"). The omission is deliberate
and recorded here rather than worked around.