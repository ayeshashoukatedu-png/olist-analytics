-- Phase 8 — performance indexes for the 16 analytics queries.
-- PKs (including composite PKs) are auto-indexed by SQLite; this file
-- covers only non-PK columns used in JOIN / WHERE / ORDER BY clauses.
-- Applied after schema.sql + ingest, before the query run in pipeline.py.

CREATE INDEX IF NOT EXISTS ix_order_items_product_id
    ON order_items(product_id);

CREATE INDEX IF NOT EXISTS ix_order_items_seller_id
    ON order_items(seller_id);

CREATE INDEX IF NOT EXISTS ix_order_items_order_id
    ON order_items(order_id);

CREATE INDEX IF NOT EXISTS ix_order_payments_order_id
    ON order_payments(order_id);

CREATE INDEX IF NOT EXISTS ix_order_reviews_order_id
    ON order_reviews(order_id);

CREATE INDEX IF NOT EXISTS ix_orders_customer_id
    ON orders(customer_id);

CREATE INDEX IF NOT EXISTS ix_orders_purchase_ts
    ON orders(order_purchase_timestamp);

CREATE INDEX IF NOT EXISTS ix_orders_status
    ON orders(order_status);

CREATE INDEX IF NOT EXISTS ix_customers_unique_id
    ON customers(customer_unique_id);

CREATE INDEX IF NOT EXISTS ix_customers_state
    ON customers(customer_state);

CREATE INDEX IF NOT EXISTS ix_products_category
    ON products(product_category_name);