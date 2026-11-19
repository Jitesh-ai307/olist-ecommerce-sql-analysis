-- Step 3: Data quality checks
USE olist_db;

-- Order status distribution
SELECT order_status, COUNT(*) AS cnt FROM orders GROUP BY order_status ORDER BY cnt DESC;

-- Missing delivery dates (should only be non-delivered orders)
SELECT order_status, COUNT(*) AS missing_delivery
FROM orders WHERE order_delivered_customer_date IS NULL GROUP BY order_status;

-- Duplicate check
SELECT order_id, COUNT(*) FROM orders GROUP BY order_id HAVING COUNT(*) > 1;

-- Products without category
SELECT COUNT(*) AS no_category FROM products WHERE product_category_name IS NULL;

-- Orders with no items
SELECT COUNT(*) FROM orders o LEFT JOIN order_items i ON o.order_id = i.order_id
WHERE i.order_id IS NULL;

-- Reusable view: only delivered orders (use this for revenue analysis)
CREATE OR REPLACE VIEW delivered_orders AS
SELECT * FROM orders WHERE order_status = 'delivered';
