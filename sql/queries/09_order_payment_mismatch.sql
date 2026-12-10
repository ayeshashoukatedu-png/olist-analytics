WITH order_totals AS (
    SELECT
        order_id,
        SUM(price + freight_value) AS items_total
    FROM order_items
    GROUP BY order_id
),
payment_totals AS (
    SELECT
        order_id,
        SUM(payment_value) AS paid_total
    FROM order_payments
    GROUP BY order_id
)
SELECT
    o.order_id,
    o.order_status,
    ROUND(COALESCE(ot.items_total, 0.0), 2) AS items_total,
    ROUND(COALESCE(pt.paid_total, 0.0), 2) AS paid_total,
    ROUND(COALESCE(pt.paid_total, 0.0) - COALESCE(ot.items_total, 0.0), 2) AS payment_diff
FROM orders o
LEFT JOIN order_totals ot ON o.order_id = ot.order_id
LEFT JOIN payment_totals pt ON o.order_id = pt.order_id
WHERE ABS(COALESCE(pt.paid_total, 0.0) - COALESCE(ot.items_total, 0.0)) > 0.05
ORDER BY ABS(COALESCE(pt.paid_total, 0.0) - COALESCE(ot.items_total, 0.0)) DESC
LIMIT 100;