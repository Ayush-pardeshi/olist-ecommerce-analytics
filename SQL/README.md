# SQL Analysis – Olist E-Commerce Project

## Overview

This folder contains SQL scripts used to analyse the Brazilian Olist e-commerce dataset using MySQL.

The analysis focuses on sales performance, order trends, delivery performance, customer purchasing behaviour, product performance and customer reviews.

**Database:** `olist_ecommerce`
**SQL environment:** MySQL

## Database Tables Used

| Table | Purpose |
|---|---|
| `olist_orders_dataset` | Order details, status and timestamps |
| `olist_customers_dataset` | Customer IDs, unique customer IDs and states |
| `olist_order_payments_dataset` | Payment types and payment values |
| `olist_order_items_dataset` | Products, item prices and freight |
| `olist_products_dataset` | Product catalogue and categories |
| `olist_order_reviews_dataset` | Customer review scores |
| `product_category_name_translation` | Portuguese-to-English category mapping |

## Analysis Scripts

### 01 – Sales and Orders (`01_sales_and_orders.sql`)

Analyses overall sales and order performance.

- Total orders and order-status distribution
- Total payment revenue
- Average order value (AOV)
- Monthly payment revenue
- Revenue by payment type
- Highest-value orders

### 02 – Delivery Analysis (`02_delivery_analysis.sql`)

Evaluates delivery speed and reliability.

- Average delivery time in days
- On-time versus late deliveries
- On-time delivery percentage
- Average delivery time by customer state
- Late-delivery percentage by customer state

### 03 – Customer Analysis (`03_customer_analysis.sql`)

Examines customer purchasing behaviour using `customer_unique_id`.

- Total registered unique customers
- Unique customers with delivered orders
- One-time versus repeat customers
- Distribution of delivered orders per customer
- Average delivered orders per customer
- Customer distribution by state
- Delivered payment revenue by customer state

Customer purchase-frequency analysis uses delivered orders to maintain consistency with the Python RFM analysis.

### 04 – Product Performance and Reviews (`04_products_and_reviews.sql`)

Evaluates product performance and customer feedback.

- Total products in the catalogue
- Product count by category
- Top product categories by delivered item revenue
- Top products by delivered item revenue
- Review-score distribution
- Average review score
- Average review score by customer state

Product revenue is calculated using item prices and excludes freight charges.

## Key SQL Concepts Used

- `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`
- Aggregate functions: `COUNT`, `SUM`, `AVG`
- Joins: `INNER JOIN`, `LEFT JOIN`
- Common Table Expressions (CTEs)
- Window functions
- `CASE` expressions
- `CAST` and `DECIMAL` conversions
- Date parsing and date calculations
- Subqueries and conditional aggregation

## Important Data Handling Notes

The imported source tables contain several fields stored as text (`LONGTEXT`). Numeric calculations therefore explicitly convert values using `CAST`.

Timestamp calculations use `STR_TO_DATE` to interpret the source date strings.

Customer analysis distinguishes between:

- `customer_id`: identifies a customer record associated with an order.
- `customer_unique_id`: identifies the same customer across multiple orders.

The customer repeat-purchase analysis uses `customer_unique_id` and delivered orders.

## How to Run the SQL Scripts

1. Install and start MySQL Server.
2. Import the Olist source dataset into a database named `olist_ecommerce`.
3. Ensure the required source tables are available.
4. Open Command Prompt.
5. Run the scripts using the MySQL command-line client.

Example:

```cmd
"C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p < "C:\path\to\SQL\analysis\01_sales_and_orders.sql"
```

Replace the example path with the actual project location.

Run the other scripts by changing the filename to:

- `02_delivery_analysis.sql`
- `03_customer_analysis.sql`
- `04_products_and_reviews.sql`

## Project Integration

SQL analysis is one part of the broader project, alongside:

- Python data cleaning and analysis
- Customer segmentation using RFM and K-Means
- Power BI dashboard and reporting
- A local LLM-powered analytics assistant
