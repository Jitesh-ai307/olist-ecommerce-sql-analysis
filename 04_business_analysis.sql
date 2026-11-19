-- Step 4: Business questions (Olist E-commerce) | MySQL 8+
USE olist_db;

-- ========== A. KPIs (Basic) ==========
-- Q1. Total orders, customers, revenue, avg order value
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
       ROUND(SUM(p.payment_value), 2) AS total_revenue,
       ROUND(SUM(p.payment_value) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM delivered_orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_payments p ON o.order_id = p.order_id;

-- Q2. Top 10 states by revenue
SELECT c.customer_state, ROUND(SUM(p.payment_value), 2) AS revenue
FROM delivered_orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_payments p ON o.order_id = p.order_id
GROUP BY c.customer_state ORDER BY revenue DESC LIMIT 10;

-- Q3. Payment type share (%)
SELECT payment_type, COUNT(*) AS cnt,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM order_payments GROUP BY payment_type ORDER BY cnt DESC;

-- ========== B. Time trends (GROUP BY + CTE + LAG) ==========
-- Q4. Monthly revenue with month-over-month growth %
WITH monthly AS (
    SELECT DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS ym,
           SUM(p.payment_value) AS revenue
    FROM delivered_orders o
    JOIN order_payments p ON o.order_id = p.order_id
    GROUP BY ym
)
SELECT ym, ROUND(revenue, 2) AS revenue,
       ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY ym))
             / LAG(revenue) OVER (ORDER BY ym), 2) AS mom_growth_pct
FROM monthly ORDER BY ym;

-- Q5. Busiest day of week and hour
SELECT DAYNAME(order_purchase_timestamp) AS day_name, COUNT(*) AS orders
FROM orders GROUP BY day_name ORDER BY orders DESC;

-- ========== C. Products ==========
-- Q6. Top 10 categories by revenue (English names)
SELECT COALESCE(t.product_category_name_english, 'unknown') AS category,
       ROUND(SUM(i.price), 2) AS revenue, COUNT(*) AS items_sold
FROM order_items i
JOIN products pr ON i.product_id = pr.product_id
LEFT JOIN product_category_translation t ON pr.product_category_name = t.product_category_name
JOIN delivered_orders o ON i.order_id = o.order_id
GROUP BY category ORDER BY revenue DESC LIMIT 10;

-- Q7. Top 3 products in each category (ROW_NUMBER + PARTITION BY)
WITH product_rev AS (
    SELECT pr.product_category_name AS category, i.product_id, SUM(i.price) AS revenue
    FROM order_items i JOIN products pr ON i.product_id = pr.product_id
    GROUP BY pr.product_category_name, i.product_id
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM product_rev
)
SELECT * FROM ranked WHERE rn <= 3;

-- Q8. Price band analysis (CASE WHEN)
SELECT CASE WHEN price < 50 THEN 'Low (<50)'
            WHEN price <= 200 THEN 'Mid (50-200)'
            ELSE 'Premium (>200)' END AS price_band,
       COUNT(*) AS items, ROUND(SUM(price), 2) AS revenue
FROM order_items GROUP BY price_band;

-- ========== D. Customers ==========
-- Q9. New vs repeat customers
WITH cust_orders AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_cnt
    FROM orders o JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN order_cnt = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM cust_orders GROUP BY customer_type;

-- Q10. Customer tiers by total spend (CTE + CASE WHEN)
WITH spend AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spent
    FROM delivered_orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_payments p ON o.order_id = p.order_id
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN total_spent >= 1000 THEN 'Gold'
            WHEN total_spent >= 300 THEN 'Silver'
            ELSE 'Bronze' END AS tier,
       COUNT(*) AS customers, ROUND(SUM(total_spent), 2) AS revenue
FROM spend GROUP BY tier ORDER BY revenue DESC;

-- Q11. Top 10 customers by spend with rank (DENSE_RANK)
WITH spend AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spent
    FROM delivered_orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_payments p ON o.order_id = p.order_id
    GROUP BY c.customer_unique_id
)
SELECT customer_unique_id, ROUND(total_spent, 2) AS total_spent,
       DENSE_RANK() OVER (ORDER BY total_spent DESC) AS rnk
FROM spend ORDER BY rnk LIMIT 10;

-- ========== E. Delivery & Reviews ==========
-- Q12. Average delivery days and late-delivery %
SELECT ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 1) AS avg_delivery_days,
       ROUND(100 * SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS late_pct
FROM delivered_orders WHERE order_delivered_customer_date IS NOT NULL;

-- Q13. Does late delivery hurt review score?
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'Late' ELSE 'On time' END AS delivery_status,
       ROUND(AVG(r.review_score), 2) AS avg_review, COUNT(*) AS orders
FROM delivered_orders o JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;

-- Q14. States with slowest delivery (HAVING)
SELECT c.customer_state,
       ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 1) AS avg_days,
       COUNT(*) AS orders
FROM delivered_orders o JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state HAVING COUNT(*) > 100
ORDER BY avg_days DESC LIMIT 5;

-- ========== F. Sellers ==========
-- Q15. Top 10 sellers by revenue + average review score
WITH seller_rev AS (
    SELECT i.seller_id, SUM(i.price) AS revenue, COUNT(DISTINCT i.order_id) AS orders
    FROM order_items i JOIN delivered_orders o ON i.order_id = o.order_id
    GROUP BY i.seller_id
), seller_score AS (
    SELECT i.seller_id, AVG(r.review_score) AS avg_score
    FROM order_items i JOIN order_reviews r ON i.order_id = r.order_id
    GROUP BY i.seller_id
)
SELECT sr.seller_id, ROUND(sr.revenue, 2) AS revenue, sr.orders, ROUND(ss.avg_score, 2) AS avg_score
FROM seller_rev sr JOIN seller_score ss ON sr.seller_id = ss.seller_id
ORDER BY sr.revenue DESC LIMIT 10;
