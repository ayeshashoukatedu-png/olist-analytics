WITH customer_first_order AS (
    SELECT
        c.customer_unique_id,
        MIN(strftime('%Y-%m', o.order_purchase_timestamp)) AS cohort_month
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_purchase_timestamp IS NOT NULL
    GROUP BY c.customer_unique_id
),
customer_activity AS (
    SELECT DISTINCT
        c.customer_unique_id,
        strftime('%Y-%m', o.order_purchase_timestamp) AS activity_month
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_purchase_timestamp IS NOT NULL
)
SELECT
    cfo.cohort_month,
    ca.activity_month,
    COUNT(DISTINCT ca.customer_unique_id) AS active_customers
FROM customer_first_order cfo
JOIN customer_activity ca ON cfo.customer_unique_id = ca.customer_unique_id
GROUP BY cfo.cohort_month, ca.activity_month
ORDER BY cfo.cohort_month, ca.activity_month;