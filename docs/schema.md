#### `docs/schema.md`
```markdown
# Database Schema Overview

The SQLite database (`data/olist.db`) is defined in `sql/schema.sql` with foreign-key enforcement enabled (`PRAGMA foreign_keys = ON`).

## Core Tables

* `category_translation` — Maps Portuguese `product_category_name` to `product_category_name_english`.
* `geolocation` — Zip code prefix coordinates (`geolocation_zip_code_prefix`), city, and state.
* `customers` — Customer records (`customer_id` PK) and recurring customer identifier (`customer_unique_id`).
* `sellers` — Seller records (`seller_id` PK), zip prefix, city, and state.
* `products` — Product catalog (`product_id` PK), category reference, dimensions, and weight.
* `orders` — Order lifecycle records (`order_id` PK, `customer_id` FK), status, and timestamps.
* `order_items` — Line items (`(order_id, order_item_id)` composite PK, FKs to `orders`, `products`, `sellers`), `price`, and `freight_value`.
* `order_payments` — Payment installments and totals (`(order_id, payment_sequential)` composite PK, FK to `orders`).
* `order_reviews` — Customer review scores and timestamps (`(review_id, order_id)` composite PK, FK to `orders`).