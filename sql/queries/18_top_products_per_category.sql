-- Purpose: top-3 products by revenue within each category — demonstrates the
--          three ranking window functions side-by-side. ROW_NUMBER breaks ties
--          arbitrarily, RANK leaves gaps, DENSE_RANK does not. Ranked output
--          shows the difference when ties occur.
-- Assumptions: product_category_name from products; translation optional.
-- Validation: for each category, the ROW_NUMBER=1 row has max revenue in that
--             category. When tie revenue occurs, RANK > DENSE_RANK.
-- Demonstrates: ROW_NUMBER(), RANK(), DENSE_RANK(), PARTITION BY.
WITH product_revenue AS (
    SELECT
        p.product_id,
        COALESCE(ct.product_category_name_english, p.product_category_name, 'uncategorized') AS category_name,
        ROUND(SUM(oi.price), 2) AS revenue,
        COUNT(*)                AS units_sold
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_translation ct
        ON p.product_category_name = ct.product_category_name
    GROUP BY p.product_id, category_name
),
ranked AS (
    SELECT
        category_name,
        product_id,
        revenue,
        units_sold,
        ROW_NUMBER() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rn,
        RANK()       OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rnk,
        DENSE_RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS drnk
    FROM product_revenue
)
SELECT category_name, product_id, revenue, units_sold, rn, rnk, drnk
FROM ranked
WHERE rn <= 3
ORDER BY category_name, rn;