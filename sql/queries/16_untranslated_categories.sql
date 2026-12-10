-- Purpose: list every category present in products that has no English translation.
-- Assumptions: a category "missing" from product_category_translation is
--              genuinely untranslated, not a join-key typo — verify by eye
--              before treating as a data quality finding.
-- Validation: count should equal the difference between
--             COUNT(DISTINCT products.product_category_name)
--             and COUNT(product_category_translation.product_category_name).
--             2 rows expected on Olist — see docs/decisions.md.
SELECT DISTINCT
    p.product_category_name
FROM products p
LEFT JOIN product_category_translation ct
    ON ct.product_category_name = p.product_category_name
WHERE p.product_category_name IS NOT NULL
AND ct.product_category_name IS NULL
ORDER BY p.product_category_name;