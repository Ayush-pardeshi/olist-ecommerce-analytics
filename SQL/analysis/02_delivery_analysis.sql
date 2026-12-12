
-- ============================================================
-- OLIST E-COMMERCE ANALYSIS
-- 02 - DELIVERY PERFORMANCE
-- Database: olist_ecommerce
-- ============================================================

USE olist_ecommerce;

-- 1. Average delivery time in days for delivered orders
SELECT
    ROUND(AVG(
        TIMESTAMPDIFF(
            SECOND,
            STR_TO_DATE(order_purchase_timestamp, '%Y-%m-%d %H:%i:%s'),
            STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
        ) / 86400
    ), 2) AS average_delivery_days
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND STR_TO_DATE(order_purchase_timestamp, '%Y-%m-%d %H:%i:%s') IS NOT NULL
  AND STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL;

-- 2. On-time versus late deliveries
SELECT
    CASE
        WHEN STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
           <= STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
        THEN 'On Time'
        ELSE 'Late'
    END AS delivery_status,
    COUNT(*) AS total_orders
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
  AND STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
GROUP BY delivery_status;

-- 3. On-time and late delivery percentages
SELECT
    COUNT(*) AS valid_delivered_orders,
    SUM(
        CASE
            WHEN STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
               <= STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,
    SUM(
        CASE
            WHEN STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
               > STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
            THEN 1 ELSE 0
        END
    ) AS late_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
                   <= STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND STR_TO_DATE(order_delivered_customer_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
  AND STR_TO_DATE(order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL;

-- 4. Average delivery days by customer state
SELECT
    c.customer_state,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(
        TIMESTAMPDIFF(
            SECOND,
            STR_TO_DATE(o.order_purchase_timestamp, '%Y-%m-%d %H:%i:%s'),
            STR_TO_DATE(o.order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
        ) / 86400
    ), 2) AS average_delivery_days
FROM olist_orders_dataset o
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND STR_TO_DATE(o.order_purchase_timestamp, '%Y-%m-%d %H:%i:%s') IS NOT NULL
  AND STR_TO_DATE(o.order_delivered_customer_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
GROUP BY c.customer_state
ORDER BY average_delivery_days DESC;

-- 5. Late delivery percentage by customer state
SELECT
    c.customer_state,
    COUNT(*) AS valid_delivered_orders,
    SUM(
        CASE
            WHEN STR_TO_DATE(o.order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
               > STR_TO_DATE(o.order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
            THEN 1 ELSE 0
        END
    ) AS late_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN STR_TO_DATE(o.order_delivered_customer_date, '%Y-%m-%d %H:%i:%s')
                   > STR_TO_DATE(o.order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s')
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 2
    ) AS late_percentage
FROM olist_orders_dataset o
JOIN olist_customers_dataset c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND STR_TO_DATE(o.order_delivered_customer_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
  AND STR_TO_DATE(o.order_estimated_delivery_date, '%Y-%m-%d %H:%i:%s') IS NOT NULL
GROUP BY c.customer_state
ORDER BY late_percentage DESC;
