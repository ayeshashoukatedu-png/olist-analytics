SELECT
    customer_orders,
    COUNT(*) AS customer_count,
    ROUND(AVG(customer_spend), 2) AS avg_customer_spend
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS customer_orders,
        COALESCE(SUM(oi.price + oi.freight_value), 0.0) AS customer_spend
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_unique_id
) cust
GROUP BY customer_orders
ORDER BY customer_orders;