SELECT
    oi.seller_id,
    COUNT(*) AS shipped_items,
    ROUND(
        AVG(
            CASE
                WHEN o.order_delivered_carrier_date IS NOT NULL
                AND o.order_approved_at IS NOT NULL
                THEN julianday(o.order_delivered_carrier_date) - julianday(o.order_approved_at)
            END
        ),
        2
    ) AS avg_days_to_carrier,
    SUM(
        CASE
            WHEN o.order_delivered_carrier_date IS NOT NULL
            AND oi.shipping_limit_date IS NOT NULL
            AND julianday(o.order_delivered_carrier_date) > julianday(oi.shipping_limit_date)
            THEN 1 ELSE 0
        END
    ) AS late_to_carrier_count
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
GROUP BY oi.seller_id
HAVING COUNT(*) >= 20
ORDER BY late_to_carrier_count DESC
LIMIT 25;