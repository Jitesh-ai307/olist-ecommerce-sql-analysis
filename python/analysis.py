"""
Olist E-Commerce Analysis: Python + MySQL
Author: Jitesh Solanki

Run:  python analysis.py
Set DB details with environment variables (or edit the defaults below):
    DB_USER, DB_PASSWORD, DB_HOST, DB_NAME
Charts are saved to ../images/
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # no pop-up windows; just save PNG files
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text

sns.set_theme(style="whitegrid")

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "your password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "olist_ecommerce")

engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}")
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
os.makedirs(IMG_DIR, exist_ok=True)


def run_query(sql):
    """Run SQL on MySQL and return a DataFrame with numeric columns converted."""
    df = pd.read_sql(text(sql), engine)
    for col in df.columns:
        if df[col].dtype == object:
            try:
                df[col] = pd.to_numeric(df[col])
            except (ValueError, TypeError):
                pass
    return df


def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, f"{name}.png"), dpi=150)
    plt.close()

# ---------- Business KPIs ----------
print('\n=== Business KPIs ===')
sql = """
SELECT
    COUNT(DISTINCT o.order_id)                              AS total_orders,
    COUNT(DISTINCT c.customer_unique_id)                    AS unique_customers,
    ROUND(SUM(p.payment_value), 2)                          AS total_revenue,
    ROUND(SUM(p.payment_value) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM orders o
JOIN customers c       ON o.customer_id = c.customer_id
JOIN order_payments p  ON o.order_id = p.order_id
WHERE o.order_status = 'delivered';
"""
df = run_query(sql)
print(df.to_string(index=False))


# ---------- Monthly Revenue Trend ----------
print('\n=== Monthly Revenue Trend ===')
sql = """
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id)                        AS orders,
    ROUND(SUM(p.payment_value), 2)                    AS revenue
FROM orders o
JOIN order_payments p ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
HAVING month BETWEEN '2017-01' AND '2018-08'   -- 2016 and Sep-2018 data are very sparse
ORDER BY month;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(df['month'], df['revenue'], marker='o', color='#1f77b4')
ax.set_title('Monthly Revenue (Delivered Orders)')
ax.set_xlabel('Month'); ax.set_ylabel('Revenue (BRL)')
plt.xticks(rotation=60)
save('02_monthly_revenue')


# ---------- Month-over-Month Growth ----------
print('\n=== Month-over-Month Growth ===')
sql = """
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        SUM(p.payment_value)                              AS revenue
    FROM orders o
    JOIN order_payments p ON o.order_id = p.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY month))
              / LAG(revenue) OVER (ORDER BY month), 2) AS mom_growth_pct
FROM monthly
WHERE month BETWEEN '2017-01' AND '2018-08'
ORDER BY month;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(11, 5))
colors = ['#2ca02c' if v >= 0 else '#d62728' for v in df['mom_growth_pct'].fillna(0)]
ax.bar(df['month'], df['mom_growth_pct'].fillna(0), color=colors)
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('Month-over-Month Revenue Growth (%)')
ax.set_xlabel('Month'); ax.set_ylabel('Growth %')
plt.xticks(rotation=60)
save('03_growth')


# ---------- Top 10 Product Categories ----------
print('\n=== Top 10 Product Categories ===')
sql = """
SELECT
    COALESCE(t.product_category_name_english, pr.product_category_name, 'unknown') AS category,
    ROUND(SUM(oi.price), 2) AS revenue,
    COUNT(*)                AS items_sold
FROM order_items oi
JOIN orders o    ON oi.order_id = o.order_id
JOIN products pr ON oi.product_id = pr.product_id
LEFT JOIN category_translation t ON pr.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=df, y='category', x='revenue', ax=ax, color='#4c72b0')
ax.set_title('Top 10 Categories by Revenue')
ax.set_xlabel('Revenue (BRL)'); ax.set_ylabel('')
save('04_top_categories')


# ---------- Order Status Distribution ----------
print('\n=== Order Status Distribution ===')
sql = """
SELECT
    order_status,
    COUNT(*) AS orders,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM orders
GROUP BY order_status
ORDER BY orders DESC;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=df, x='order_status', y='orders', ax=ax, color='#55a868')
ax.set_yscale('log')
ax.set_title('Orders by Status (log scale)')
ax.set_xlabel(''); ax.set_ylabel('Orders')
plt.xticks(rotation=30)
save('05_order_status')


# ---------- Payment Methods ----------
print('\n=== Payment Methods ===')
sql = """
SELECT
    payment_type,
    COUNT(DISTINCT order_id)    AS orders,
    ROUND(SUM(payment_value), 2) AS revenue,
    ROUND(100 * SUM(payment_value) / SUM(SUM(payment_value)) OVER (), 2) AS revenue_pct,
    ROUND(AVG(payment_installments), 1) AS avg_installments
FROM order_payments
GROUP BY payment_type
ORDER BY revenue DESC;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(7, 7))
d = df[df['payment_type'] != 'not_defined']
ax.pie(d['revenue'], labels=d['payment_type'], autopct='%1.1f%%', startangle=90)
ax.set_title('Revenue Share by Payment Type')
save('06_payment_types')


# ---------- Revenue by Customer State ----------
print('\n=== Revenue by Customer State ===')
sql = """
SELECT
    c.customer_state AS state,
    COUNT(DISTINCT o.order_id)     AS orders,
    ROUND(SUM(p.payment_value), 2) AS revenue
FROM orders o
JOIN customers c      ON o.customer_id = c.customer_id
JOIN order_payments p ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY revenue DESC
LIMIT 10;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(data=df, x='state', y='revenue', ax=ax, color='#c44e52')
ax.set_title('Top 10 States by Revenue')
ax.set_xlabel('State'); ax.set_ylabel('Revenue (BRL)')
save('07_states')


# ---------- Delivery Performance ----------
print('\n=== Delivery Performance ===')
sql = """
SELECT
    ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 1) AS avg_delivery_days,
    ROUND(AVG(DATEDIFF(order_estimated_delivery_date, order_delivered_customer_date)), 1) AS avg_days_before_estimate,
    ROUND(100 * SUM(order_delivered_customer_date > order_estimated_delivery_date) / COUNT(*), 2) AS late_delivery_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;
"""
df = run_query(sql)
print(df.to_string(index=False))


# ---------- Review Score vs Late Delivery ----------
print('\n=== Review Score vs Late Delivery ===')
sql = """
SELECT
    CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
         THEN 'Late' ELSE 'On time' END AS delivery_status,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    COUNT(*)                      AS reviews
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(6, 5))
sns.barplot(data=df, x='delivery_status', y='avg_review_score', ax=ax, palette=['#d62728', '#2ca02c'] if df.iloc[0]['delivery_status']=='Late' else ['#2ca02c', '#d62728'])
ax.set_ylim(0, 5)
ax.set_title('Average Review Score: Late vs On-time')
ax.set_xlabel(''); ax.set_ylabel('Avg review score')
save('09_reviews_vs_delay')


# ---------- Repeat vs One-time Customers ----------
print('\n=== Repeat vs One-time Customers ===')
sql = """
WITH cust AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS orders
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE WHEN orders = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
    COUNT(*) AS customers,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM cust
GROUP BY customer_type;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(df['customers'], labels=df['customer_type'], autopct='%1.1f%%', startangle=90)
ax.set_title('One-time vs Repeat Customers')
save('10_repeat_customers')


# ---------- Top 10 Sellers ----------
print('\n=== Top 10 Sellers ===')
sql = """
SELECT
    oi.seller_id,
    s.seller_state,
    COUNT(DISTINCT oi.order_id) AS orders,
    ROUND(SUM(oi.price), 2)     AS revenue
FROM order_items oi
JOIN orders o  ON oi.order_id = o.order_id
JOIN sellers s ON oi.seller_id = s.seller_id
WHERE o.order_status = 'delivered'
GROUP BY oi.seller_id, s.seller_state
ORDER BY revenue DESC
LIMIT 10;
"""
df = run_query(sql)
print(df.to_string(index=False))
fig, ax = plt.subplots(figsize=(10, 5))
df['seller'] = df['seller_id'].str[:8]
sns.barplot(data=df, y='seller', x='revenue', ax=ax, color='#8172b2')
ax.set_title('Top 10 Sellers by Revenue')
ax.set_xlabel('Revenue (BRL)'); ax.set_ylabel('Seller (first 8 chars of ID)')
save('11_top_sellers')


# ---------- Peak Ordering Days and Hours ----------
print('\n=== Peak Ordering Days and Hours ===')
sql = """
SELECT
    WEEKDAY(order_purchase_timestamp) AS weekday_no,   -- 0 = Monday
    HOUR(order_purchase_timestamp)    AS hour_of_day,
    COUNT(*)                          AS orders
FROM orders
GROUP BY weekday_no, hour_of_day
ORDER BY weekday_no, hour_of_day;
"""
df = run_query(sql)
print(df.to_string(index=False))
pivot = df.pivot(index='weekday_no', columns='hour_of_day', values='orders').fillna(0)
pivot.index = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
fig, ax = plt.subplots(figsize=(12, 5))
sns.heatmap(pivot, cmap='YlOrRd', ax=ax)
ax.set_title('Orders by Weekday and Hour')
ax.set_xlabel('Hour of day'); ax.set_ylabel('')
save('12_peak_time')


print('\nDone. Charts saved in the images/ folder.')
