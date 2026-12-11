-- Purpose: for each customer (identified by customer_unique_id), show their
--          orders in chronological order with the sequence number, days since
--          their previous order, and days until their next order — the raw
--          signals a retention analyst would use to spot churn risk.
-- Assumptions: a customer is a customer_unique_id (can span multiple
--              customer_id values, per Phase 2 finding #2).
--              order_purchase_timestamp is ISO-8601 text.
-- Validation: first order per customer has seq=1 and days_since_prev=NaN.
--             Last order per customer has days_until_next=NaN.
-- Demonstrates: ROW_NUMBER(), LAG(), LEAD(), PARTITION BY.
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp,
        julianday(o.order_purchase_timestamp) AS jd
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_purchase_timestamp IS NOT NULL
    AND o.order_status = 'delivered'
),
sequenced AS (
    SELECT
        customer_unique_id,
        order_id,
        order_purchase_timestamp,
        jd,                                   -- carry jd through so the outer query can use it
        ROW_NUMBER() OVER (
            PARTITION BY customer_unique_id
            ORDER BY order_purchase_timestamp
        ) AS seq,
        LAG(jd)  OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS prev_jd,
        LEAD(jd) OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS next_jd
    FROM customer_orders
)
SELECT
    customer_unique_id,
    order_id,
    order_purchase_timestamp,
    seq,
    ROUND(jd - prev_jd, 2) AS days_since_prev,
    ROUND(next_jd - jd, 2) AS days_until_next
FROM sequenced
WHERE seq >= 2            -- repeat customers only (Phase 2 finding: 3.12% of people)
ORDER BY customer_unique_id, seq
LIMIT 100;