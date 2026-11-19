# Olist E-commerce Sales Analysis (MySQL)

## Objective
Analyze ~100k orders from the Olist Brazilian marketplace to understand revenue trends, customer behavior, product performance, delivery efficiency and seller quality.

## Tools
MySQL 8, MySQL Workbench

## Dataset
Kaggle: "Brazilian E-Commerce Public Dataset by Olist" (8 CSV files; geolocation file not used).

## Project Structure
| File | Purpose |
|---|---|
| 01_setup_schema.sql | Database and table creation |
| 02_load_data.sql | CSV import + row-count check |
| 03_data_cleaning.sql | Data quality checks, `delivered_orders` view |
| 04_business_analysis.sql | 15 business questions |

## SQL Concepts Used
JOINs (inner/left), GROUP BY / HAVING, CASE WHEN, CTEs (single and multiple), window functions (ROW_NUMBER, DENSE_RANK, LAG, SUM OVER), date functions, views, COALESCE/NULLIF.

## Key Insights (fill in after running)
- Total revenue / orders / AOV: 
- Top states and categories: 
- Month-over-month growth trend: 
- Repeat customer %: 
- Late delivery % and impact on reviews: 

## Recommendations (fill in)
1. 
2. 
3. 
