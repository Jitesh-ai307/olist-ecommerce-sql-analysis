# Olist Brazilian E-Commerce Analysis (SQL + Python)

End-to-end analysis of the Olist e-commerce dataset using **MySQL** for querying and **Python (Pandas, Matplotlib, Seaborn)** for analysis and visualization.

## Business Questions
1. **Business KPIs**: What are the overall size and health of the business? (orders, customers, revenue, average order value)
2. **Monthly Revenue Trend**: How does revenue and order volume change month over month?
3. **Month-over-Month Growth**: How fast is revenue growing or falling each month? (window function LAG)
4. **Top 10 Product Categories**: Which product categories bring the most revenue?
5. **Order Status Distribution**: What share of orders is delivered, cancelled, shipped, etc.?
6. **Payment Methods**: Which payment methods do customers prefer?
7. **Revenue by Customer State**: Which states generate the most revenue?
8. **Delivery Performance**: How long does delivery take, and what percent of orders arrive later than promised?
9. **Review Score vs Late Delivery**: Do late deliveries lead to worse customer reviews?
10. **Repeat vs One-time Customers**: What share of customers come back to buy again?
11. **Top 10 Sellers**: Which sellers contribute the most revenue?
12. **Peak Ordering Days and Hours**: On which weekday and hour do customers order the most?

## Dataset
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle): about 100k orders from 2016 to 2018 across 8 related tables (customers, orders, order items, payments, reviews, products, sellers, category translation).

## Tech Stack
MySQL 8, Python 3, Pandas, SQLAlchemy, PyMySQL, Matplotlib, Seaborn, Jupyter Notebook

## Project Structure
```
olist-ecommerce-analysis/
├── sql/olist_analysis_queries.sql    # all 12 queries (joins, CTEs, window functions)
├── python/analysis.py                # runs the queries and saves charts
├── notebooks/olist_analysis.ipynb    # same analysis with explanations
├── images/                           # generated charts
└── requirements.txt
```

## How to Run
1. Download the dataset from Kaggle and import the CSVs into a MySQL database (e.g. `olist`).
2. Install packages: `pip install -r requirements.txt`
3. Set your DB details (`DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_NAME`) as environment variables, or edit them in the script/notebook.
4. Run `python python/analysis.py`, or open the notebook in Jupyter.

> Table names assumed: `customers, orders, order_items, order_payments, order_reviews, products, sellers, category_translation`. Rename in the SQL if yours differ.

## SQL Concepts Used
JOINs (inner and left), GROUP BY / HAVING, CTEs, window functions (`LAG`, `SUM() OVER`), `CASE WHEN`, date functions (`DATE_FORMAT`, `DATEDIFF`, `WEEKDAY`, `HOUR`), `COALESCE`.

## Key Insights

| Area | Finding |
|---|---|
| Overall | 96,477 delivered orders, 93,357 unique customers, total revenue R$15.42M, average order value R$159.86 |
| Growth | Monthly revenue grew from R$0.13M (Jan 2017) to R$0.99M (Aug 2018). Peak in Nov 2017 (R$1.15M, 7,289 orders, likely Black Friday). Growth flattened in 2018 at about R$1.0-1.1M per month |
| Top categories | health_beauty (R$1.23M), watches_gifts (R$1.17M), bed_bath_table (R$1.02M) |
| Top states | SP (R$5.77M, about 37% of revenue), then RJ and MG. These three states give about 62% of revenue |
| Payments | Credit card 78% of revenue (average 3.5 installments), boleto 18% |
| Delivery | Average delivery time 12.5 days, 8.1% of orders arrive later than the estimated date |
| Reviews | On-time orders average 4.29, late orders average 2.57 |
| Customers | Only 3% are repeat customers, 97% buy once |
| Peak time | Orders peak on weekdays between 10 AM and 4 PM and around 9 PM. Saturday is the quietest day |

## Recommendations

1. Late deliveries drop the average review score from 4.29 to 2.57, so improving on-time delivery is the cheapest way to improve ratings.
2. A 3% repeat-customer rate is very low. Retention offers (coupons, email reminders) have large potential.
3. Revenue is concentrated in SP, RJ and MG. Other states are an untapped growth area.
4. Run promotions on weekdays during working hours and in November, when demand peaks.

> Note: category and seller revenue use item price (without freight), while total revenue uses payment value, so these figures are not directly additive.

## Charts
### Monthly Revenue Trend
![Monthly Revenue Trend](images/02_monthly_revenue.png)

### Month-over-Month Growth
![Month-over-Month Growth](images/03_growth.png)

### Top 10 Product Categories
![Top 10 Product Categories](images/04_top_categories.png)

### Order Status Distribution
![Order Status Distribution](images/05_order_status.png)

### Payment Methods
![Payment Methods](images/06_payment_types.png)

### Revenue by Customer State
![Revenue by Customer State](images/07_states.png)

### Review Score vs Late Delivery
![Review Score vs Late Delivery](images/09_reviews_vs_delay.png)

### Repeat vs One-time Customers
![Repeat vs One-time Customers](images/10_repeat_customers.png)

### Top 10 Sellers
![Top 10 Sellers](images/11_top_sellers.png)

### Peak Ordering Days and Hours
![Peak Ordering Days and Hours](images/12_peak_time.png)

## Author
**Jitesh Solanki**: aspiring Data Analyst (SQL, Python, Excel, Power BI), Faridabad, Haryana.
