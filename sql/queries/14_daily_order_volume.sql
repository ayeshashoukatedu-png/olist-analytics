SELECT
    date(order_purchase_timestamp) AS order_date,
    COUNT(*) AS orders_placed,
    SUM(CASE WHEN order_status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN order_status = 'canceled' THEN 1 ELSE 0 END) AS canceled_orders
FROM orders
WHERE order_purchase_timestamp IS NOT NULL
GROUP BY order_date
ORDER BY order_date;