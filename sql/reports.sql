-- Sample reports on the star schema (work in SQLite and MySQL)

-- 1. Sales by month
SELECT d.year, d.month, d.month_name, ROUND(SUM(f.sales_amount), 2) AS total_sales
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 2. Top 10 products by revenue
SELECT p.product_name, p.category, ROUND(SUM(f.sales_amount), 2) AS revenue
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- 3. Sales by region
SELECT c.region, COUNT(*) AS orders, ROUND(SUM(f.sales_amount), 2) AS revenue
FROM fact_sales f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.region
ORDER BY revenue DESC;

-- 4. Revenue by category and quarter
SELECT d.quarter, p.category, ROUND(SUM(f.sales_amount), 2) AS revenue
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY d.quarter, p.category
ORDER BY d.quarter, revenue DESC;

-- 5. Top 5 customers
SELECT c.customer_name, ROUND(SUM(f.sales_amount), 2) AS revenue
FROM fact_sales f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.customer_name
ORDER BY revenue DESC
LIMIT 5;
