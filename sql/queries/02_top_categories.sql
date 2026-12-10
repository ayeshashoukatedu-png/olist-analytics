-- Purpose: revenue, items sold, and average price per product category,
--          joining products to the English translation where available.
-- Assumptions: products.product_category_name joins product_category_translation.product_category_name.
--              Categories without a translation fall back to their Portuguese name
--              (never dropped); products with NULL category appear as 'uncategorized'.
-- Validation: sum(total_revenue) equals SUM(price) across all order_items.
SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'uncategorized'
    )                                     AS category_name,
    COUNT(oi.order_item_id)               AS items_sold,
    COUNT(DISTINCT oi.order_id)           AS distinct_orders,
    ROUND(SUM(oi.price), 2)               AS total_revenue,
    ROUND(AVG(oi.price), 2)               AS avg_item_price
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation ct
    ON p.product_category_name = ct.product_category_name
GROUP BY category_name
ORDER BY total_revenue DESC
LIMIT 25;