
-- ============================================================
-- OLIST E-COMMERCE ANALYSIS
-- 01 - SALES AND ORDERS
-- Database: olist_ecommerce
-- ============================================================

USE olist_ecommerce;

-- 1. Total number of orders
SELECT COUNT(DISTINCT order_id) AS total_orders
FROM olist_orders_dataset;

-- 2. Order status distribution
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM olist_orders_dataset),
        2
    ) AS percentage
FROM olist_orders_dataset
GROUP BY order_status
ORDER BY total_orders DESC;

-- 3. Total payment revenue
SELECT
    ROUND(SUM(CAST(payment_value AS DECIMAL(12,2))), 2)
        AS total_payment_revenue
FROM olist_order_payments_dataset;

-- 4. Average order value
-- Uses total payment revenue divided by distinct paid orders.
SELECT
    ROUND(
        SUM(CAST(p.payment_value AS DECIMAL(12,2)))
        / COUNT(DISTINCT p.order_id),
        2
    ) AS average_order_value
FROM olist_order_payments_dataset p;

-- 5. Monthly payment revenue
SELECT
    DATE_FORMAT(
        STR_TO_DATE(o.order_purchase_timestamp, '%Y-%m-%d %H:%i:%s'),
        '%Y-%m'
    ) AS purchase_month,
    ROUND(SUM(CAST(p.payment_value AS DECIMAL(12,2))), 2)
        AS monthly_revenue
FROM olist_orders_dataset o
JOIN olist_order_payments_dataset p
    ON o.order_id = p.order_id
WHERE STR_TO_DATE(o.order_purchase_timestamp, '%Y-%m-%d %H:%i:%s') IS NOT NULL
GROUP BY purchase_month
ORDER BY purchase_month;

-- 6. Revenue by payment type
SELECT
    payment_type,
    COUNT(*) AS payment_records,
    ROUND(SUM(CAST(payment_value AS DECIMAL(12,2))), 2)
        AS payment_revenue
FROM olist_order_payments_dataset
GROUP BY payment_type
ORDER BY payment_revenue DESC;

-- 7. Top 10 orders by total payment value
SELECT
    order_id,
    ROUND(SUM(CAST(payment_value AS DECIMAL(12,2))), 2)
        AS order_payment_value
FROM olist_order_payments_dataset
GROUP BY order_id
ORDER BY order_payment_value DESC
LIMIT 10;
