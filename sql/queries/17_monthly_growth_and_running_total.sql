-- Purpose: monthly revenue with month-over-month growth, running total, and
--          a 3-month moving average — the analytical view a revenue dashboard
--          needs to spot sudden drops (a Phase 6 anomaly trigger for §6.E).
-- Assumptions: order_purchase_timestamp is ISO-8601 text.
--              Revenue = sum(price + freight_value) on delivered orders only.
-- Validation: sum(monthly_revenue) == total revenue from query 01.
--              Running total's last value equals that sum.
-- Demonstrates: LAG, SUM() OVER (... ROWS), AVG() OVER (... ROWS),
--               PARTITION BY-free window, running total, moving average.
WITH monthly AS (
    SELECT
        substr(o.order_purchase_timestamp, 1, 7)   AS year_month,
        ROUND(SUM(oi.price + oi.freight_value), 2) AS monthly_revenue,
        COUNT(DISTINCT o.order_id)                 AS order_count
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    AND o.order_purchase_timestamp IS NOT NULL
    GROUP BY year_month
)
SELECT
    year_month,
    monthly_revenue,
    order_count,
    LAG(monthly_revenue) OVER (ORDER BY year_month)                        AS prev_month_revenue,
    ROUND(
        100.0 * (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year_month))
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY year_month), 0),
        2
    )                                                                       AS mom_growth_pct,
    ROUND(
        SUM(monthly_revenue) OVER (ORDER BY year_month ROWS UNBOUNDED PRECEDING),
        2
    )                                                                       AS running_total_revenue,
    ROUND(
        AVG(monthly_revenue) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),
        2
    )                                                                       AS moving_avg_3mo
FROM monthly
ORDER BY year_month;