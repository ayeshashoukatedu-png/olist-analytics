# Raw data — Olist Brazilian E-Commerce

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
The CSVs themselves are **not** committed to this repository. Only this
README is tracked, to record provenance and checksums.

## Files used

Nine CSVs, unmodified from the official Kaggle download:

| File | Purpose |
|---|---|
| `olist_customers_dataset.csv` | Customer identities and locations |
| `olist_geolocation_dataset.csv` | Zip-prefix → lat/lng mapping |
| `olist_order_items_dataset.csv` | One row per item in an order |
| `olist_order_payments_dataset.csv` | One row per payment in an order |
| `olist_order_reviews_dataset.csv` | One row per review (review_id + order_id) |
| `olist_orders_dataset.csv` | Order-level status and timestamps |
| `olist_products_dataset.csv` | Product metadata including category |
| `olist_sellers_dataset.csv` | Seller identities and locations |
| `product_category_name_translation.csv` | Portuguese → English category names (71 rows) |

## Checksums

Compute yourself with `sha256sum <file>` (Linux/macOS) or
`Get-FileHash <file> -Algorithm SHA256` (Windows). Record below.

| File | SHA-256 |
|---|---|
| `olist_customers_dataset.csv` | `983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2` |
| `olist_geolocation_dataset.csv` | `b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6` |
| `olist_orders_dataset.csv` | `8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf` |
| `olist_order_items_dataset.csv` | `0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279` |
| `olist_order_payments_dataset.csv` | `4f713964f2815dbbaa40b9488268c55aac3627bfce5aa96cf58d1f3616de3cc0` |
| `olist_order_reviews_dataset.csv` | `012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7` |
| `olist_products_dataset.csv` | `3e6569628a17fbc75fd206ee357b59e20364b9afa90f5b6cd5b4d624c58aa9cc` |
| `olist_sellers_dataset.csv` | `1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e` |
| `product_category_name_translation.csv` | `a81f0d1f27b27e7293f761bc79e3ce8f348ee39c4b3ed3e49bde38f478586278` |

## Known data-quality findings

- 2 of 73 categories present in `products` have no translation row. See
  `sql/queries/16_untranslated_categories.sql` and `docs/decisions.md`.
- `order_reviews.review_id` is not unique. PK is `(review_id, order_id)`.
- `customer_zip_code_prefix` has leading zeros in 24.1% of rows and must
  be read as text. See `docs/decisions.md`.