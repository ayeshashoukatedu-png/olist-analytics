SELECT
    o.order_status,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN o.order_delivered_customer_date IS NOT NULL
            AND o.order_estimated_delivery_date IS NOT NULL
            AND julianday(o.order_delivered_customer_date) > julianday(o.order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_deliveries,
    ROUND(
        AVG(
            CASE
                WHEN o.order_delivered_customer_date IS NOT NULL
                AND o.order_purchase_timestamp IS NOT NULL
                THEN julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)
            END
        ),
        2
    ) AS avg_actual_delivery_days,
    ROUND(
        AVG(
            CASE
                WHEN o.order_delivered_customer_date IS NOT NULL
                AND o.order_estimated_delivery_date IS NOT NULL
                THEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date)
            END
        ),
        2
    ) AS avg_delay_vs_estimate_days
FROM orders o
GROUP BY o.order_status
ORDER BY total_orders DESC;