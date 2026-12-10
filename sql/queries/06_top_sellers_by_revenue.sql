SELECT
    s.seller_id,
    s.seller_state,
    s.seller_city,
    COUNT(oi.order_item_id) AS items_sold,
    COUNT(DISTINCT oi.order_id) AS orders_fulfilled,
    ROUND(SUM(oi.price), 2) AS item_revenue,
    ROUND(SUM(oi.freight_value), 2) AS freight_revenue
FROM order_items oi
JOIN sellers s ON oi.seller_id = s.seller_id
GROUP BY s.seller_id, s.seller_state, s.seller_city
ORDER BY item_revenue DESC
LIMIT 25;