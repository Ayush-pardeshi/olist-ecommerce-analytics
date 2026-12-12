
-- ============================================================
-- OLIST E-COMMERCE ANALYSIS
-- 03 - CUSTOMER ANALYSIS
-- Database: olist_ecommerce
-- Customer-level analysis uses delivered orders.
-- ============================================================

USE olist_ecommerce;

-- 1. Total unique customers in the source dataset
SELECT
    COUNT(DISTINCT customer_unique_id) AS total_registered_customers
FROM olist_customers_dataset;

-- 2. Unique customers with delivered orders
SELECT
    COUNT(DISTINCT c.customer_unique_id) AS delivered_customers
FROM olist_orders_dataset o
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered';

-- 3. One-time versus repeat delivered customers
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE
        WHEN total_orders = 1 THEN 'One-Time Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,
    COUNT(*) AS total_customers,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS customer_percentage
FROM customer_orders
GROUP BY customer_type;

-- 4. Distribution of delivered orders per customer
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    total_orders,
    COUNT(*) AS total_customers
FROM customer_orders
GROUP BY total_orders
ORDER BY total_orders;

-- 5. Average delivered orders per unique customer
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    COUNT(*) AS total_customers,
    ROUND(AVG(total_orders), 2) AS average_orders_per_customer
FROM customer_orders;

-- 6. Delivered customer distribution by state
SELECT
    c.customer_state,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers
FROM olist_orders_dataset o
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY unique_customers DESC;

-- 7. Delivered order revenue by customer state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(
        SUM(CAST(p.payment_value AS DECIMAL(15,2))), 2
    ) AS delivered_payment_revenue
FROM olist_orders_dataset o
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
JOIN olist_order_payments_dataset p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY delivered_payment_revenue DESC;
