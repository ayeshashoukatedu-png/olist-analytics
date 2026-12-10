SELECT
    COALESCE(payment_type, 'unknown') AS payment_type,
    COUNT(*) AS payment_rows,
    COUNT(DISTINCT order_id) AS orders_count,
    ROUND(AVG(payment_installments), 2) AS avg_installments,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM order_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;