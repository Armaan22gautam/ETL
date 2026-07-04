-- =====================================================================
-- RETAIL SALES ANALYTICS QUERIES
-- This script contains SQL queries for answering common business 
-- questions based on the analytical 'sales' view.
-- =====================================================================

-- 1. Top 10 Customers by Revenue
-- Identify the high-value customers who spent the most money.
SELECT 
    customer_id,
    customer_name,
    city,
    state,
    ROUND(SUM(total_price), 2) AS total_spent
FROM sales
GROUP BY customer_id, customer_name, city, state
ORDER BY total_spent DESC
LIMIT 10;


-- 2. Highest Selling Product (by Total Quantity Sold)
-- Identify the product that was ordered the most times.
SELECT 
    product_id,
    product_name,
    category,
    SUM(quantity) AS total_quantity_sold,
    ROUND(SUM(total_price), 2) AS total_revenue
FROM sales
GROUP BY product_id, product_name, category
ORDER BY total_quantity_sold DESC
LIMIT 1;


-- 3. Monthly Revenue
-- Find the chronological distribution of sales revenue by month.
SELECT 
    DATE_FORMAT(order_date, '%Y-%m') AS month,
    ROUND(SUM(total_price), 2) AS revenue,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales
GROUP BY month
ORDER BY month;


-- 4. Average Order Value (AOV)
-- Calculate the average spending per order transaction.
SELECT 
    ROUND(SUM(total_price) / COUNT(DISTINCT order_id), 2) AS average_order_value
FROM sales;


-- 5. Revenue by Category
-- Breakdown revenue across different product categories to identify top sectors.
SELECT 
    category,
    ROUND(SUM(total_price), 2) AS revenue,
    SUM(quantity) AS total_units_sold
FROM sales
GROUP BY category
ORDER BY revenue DESC;


-- 6. Top City by Sales
-- Discover which city brings in the highest sales volume.
SELECT 
    city,
    state,
    ROUND(SUM(total_price), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales
GROUP BY city, state
ORDER BY total_revenue DESC
LIMIT 1;


-- 7. Revenue by Month of the Year (Seasonality Analysis)
-- Aggregate monthly revenue across all years to check for seasonal patterns (e.g. holiday peaks).
SELECT 
    DATE_FORMAT(order_date, '%M') AS month_name,
    DATE_FORMAT(order_date, '%m') AS month_num,
    ROUND(SUM(total_price), 2) AS total_revenue
FROM sales
GROUP BY month_name, month_num
ORDER BY month_num;
