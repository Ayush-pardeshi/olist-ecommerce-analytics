
-- ============================================================
-- OLIST E-COMMERCE ANALYSIS
-- 04 - PRODUCT PERFORMANCE AND REVIEWS
-- Database: olist_ecommerce
-- ============================================================

USE olist_ecommerce;

-- 1. Total products in the catalogue
SELECT
    COUNT(DISTINCT product_id) AS total_products
FROM olist_products_dataset;

-- 2. Product count by English category
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name,
        'Uncategorized'
    ) AS product_category,
    COUNT(DISTINCT p.product_id) AS total_products
FROM olist_products_dataset p
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
GROUP BY product_category
ORDER BY total_products DESC;

-- 3. Top 10 product categories by delivered item revenue
-- Item revenue uses product price and excludes freight.
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name,
        'Uncategorized'
    ) AS product_category,
    COUNT(DISTINCT oi.order_id) AS delivered_orders,
    COUNT(*) AS items_sold,
    ROUND(
        SUM(CAST(oi.price AS DECIMAL(15,2))), 2
    ) AS product_revenue
FROM olist_order_items_dataset oi
JOIN olist_orders_dataset o
    ON oi.order_id = o.order_id
JOIN olist_products_dataset p
    ON oi.product_id = p.product_id
LEFT JOIN product_category_name_translation t
    ON p.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY product_category
ORDER BY product_revenue DESC
LIMIT 10;

-- 4. Top 10 products by delivered item revenue
SELECT
    oi.product_id,
    COUNT(DISTINCT oi.order_id) AS delivered_orders,
    COUNT(*) AS units_sold,
    ROUND(
        SUM(CAST(oi.price AS DECIMAL(15,2))), 2
    ) AS product_revenue
FROM olist_order_items_dataset oi
JOIN olist_orders_dataset o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY oi.product_id
ORDER BY product_revenue DESC
LIMIT 10;

-- 5. Overall review score distribution
SELECT
    CAST(review_score AS UNSIGNED) AS review_score,
    COUNT(*) AS total_reviews,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS review_percentage
FROM olist_order_reviews_dataset
WHERE review_score REGEXP '^[1-5]$'
GROUP BY CAST(review_score AS UNSIGNED)
ORDER BY review_score DESC;

-- 6. Overall average review score
SELECT
    COUNT(*) AS valid_reviews,
    ROUND(
        AVG(CAST(review_score AS DECIMAL(5,2))), 2
    ) AS average_review_score
FROM olist_order_reviews_dataset
WHERE review_score REGEXP '^[1-5]$';

-- 7. Review score by customer state
SELECT
    c.customer_state,
    COUNT(*) AS total_reviews,
    ROUND(
        AVG(CAST(r.review_score AS DECIMAL(5,2))), 2
    ) AS average_review_score
FROM olist_order_reviews_dataset r
JOIN olist_orders_dataset o
    ON r.order_id = o.order_id
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
WHERE r.review_score REGEXP '^[1-5]$'
GROUP BY c.customer_state
ORDER BY average_review_score DESC;
