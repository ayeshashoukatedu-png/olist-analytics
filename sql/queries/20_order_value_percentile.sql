-- Purpose: rank every order by total_order_value into deciles, and report
--          each order's percentile within its state — which orders are the
--          high-value tail in each region, without hard-coding thresholds.
-- Assumptions: total_order_value = SUM(price + freight_value) per order,
--              from order_items. States with <5 orders are excluded to avoid
--              meaningless percentiles.
-- Validation: decile 10 contains the highest-value orders.
--             percent_rank monotonically increases with total_order_value
--             within each state.
-- Demonstrates: PERCENT_RANK(), NTILE(), ROW_NUMBER(), PARTITION BY.
WITH order_values AS (
    SELECT
        o.order_id,
        c.customer_state,
        ROUND(SUM(oi.price + oi.freight_value), 2) AS total_order_value
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id, c.customer_state
),
filtered AS (
    SELECT *
    FROM order_values
    WHERE customer_state IN (
        SELECT customer_state
        FROM order_values
        GROUP BY customer_state
        HAVING COUNT(*) >= 5
    )
)
SELECT
    customer_state,
    order_id,
    total_order_value,
    ROW_NUMBER() OVER (PARTITION BY customer_state ORDER BY total_order_value DESC) AS rank_in_state,
    ROUND(PERCENT_RANK() OVER (PARTITION BY customer_state ORDER BY total_order_value) * 100, 2) AS percentile,
    NTILE(10) OVER (PARTITION BY customer_state ORDER BY total_order_value) AS decile
FROM filtered
ORDER BY customer_state, rank_in_state
LIMIT 200;