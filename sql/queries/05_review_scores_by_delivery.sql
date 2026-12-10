SELECT
    r.review_score,
    COUNT(*) AS review_count,
    ROUND(
        AVG(
            CASE
                WHEN o.order_delivered_customer_date IS NOT NULL
                AND o.order_purchase_timestamp IS NOT NULL
                THEN julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)
            END
        ),
        2
    ) AS avg_delivery_days,
    SUM(
        CASE
            WHEN o.order_delivered_customer_date IS NOT NULL
            AND o.order_estimated_delivery_date IS NOT NULL
            AND julianday(o.order_delivered_customer_date) > julianday(o.order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_order_reviews
FROM order_reviews r
JOIN orders o ON r.order_id = o.order_id
WHERE r.review_score IS NOT NULL
GROUP BY r.review_score
ORDER BY r.review_score DESC;