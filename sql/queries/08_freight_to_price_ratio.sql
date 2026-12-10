-- Purpose: rank product categories by freight-to-price ratio, restricted to
--          categories with enough line items that the ratio is meaningful.
-- Assumptions: products.product_category_name joins product_category_translation.product_category_name.
--              Categories without a translation fall back to their Portuguese name
--              (never dropped); products with NULL category appear as 'uncategorized'.
--              A 50-line-item minimum (HAVING COUNT(*) >= 50) keeps noisy small
--              categories out of the top of the ranking, per Phase 2 finding #4
--              on minimum-volume rules for small regions/categories.
-- Validation: for each returned category, freight_to_price_ratio should equal
--             total_freight / total_price (rounded to 4 dp).
SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'uncategorized'
    )                                     AS category_name,
    COUNT(*)                              AS line_items,
    ROUND(SUM(oi.price), 2)               AS total_price,
    ROUND(SUM(oi.freight_value), 2)       AS total_freight,
    ROUND(
        CASE
            WHEN SUM(oi.price) > 0
            THEN SUM(oi.freight_value) / SUM(oi.price)
            ELSE NULL
        END,
        4
    )                                     AS freight_to_price_ratio
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_translation ct
    ON p.product_category_name = ct.product_category_name
GROUP BY category_name
HAVING COUNT(*) >= 50
ORDER BY freight_to_price_ratio DESC
LIMIT 25;