SELECT
    items_per_order,
    COUNT(*) AS order_count,
    ROUND(AVG(order_total), 2) AS avg_order_total
FROM (
    SELECT
        order_id,
        COUNT(*) AS items_per_order,
        SUM(price + freight_value) AS order_total
    FROM order_items
    GROUP BY order_id
) sub
GROUP BY items_per_order
ORDER BY items_per_order;