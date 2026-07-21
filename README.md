# Advanced Sales Analytics using Google Looker Studio

Internship-ready business intelligence project built from the provided retail sales files. The project analyzes customer, order, product, and payment behavior, prepares Looker Studio-ready CSV exports, and documents a professional dashboard design for executive sales review.

## Project Objective

The objective is to convert the supplied transactional retail dataset into a decision-ready BI dashboard. The final dashboard should help stakeholders monitor sales, profit, valid orders, average order value, monthly trends, category performance, top products, payment behavior, and customer segments.

No synthetic dataset is used. All analysis is based only on the files in this repository.

## Dataset Overview

The original mentor dataset is normalized across four source tables:

| File | Rows | Key Field | Purpose |
|---|---:|---|---|
| `customer_detail.csv` | 3,998 | `id` | Customer registration dates |
| `order_detail.csv` | 5,858 line items | `id`, `customer_id`, `sku_id`, `payment_id` | Order transactions, quantities, discounts, and order status flags |
| `sku_detail.csv` | 3,206 | `id` | Product names, categories, base prices, and COGS |
| `payment_detail.csv` | 16 | `id` | Payment method lookup |

The main analytical export is:

| File | Rows | Purpose |
|---|---:|---|
| `looker_data/master_sales_data.csv` | 5,858 | Denormalized Looker Studio source with order, product, customer, payment, RFM, CLV, cohort, and profit fields |

Important modeling note: `order_detail.csv` is line-item level. It contains 5,858 rows and 5,764 distinct order IDs because some orders contain multiple SKUs.

## Data Relationships

Use these joins to reproduce the analytical model:

| Left Table | Join Key | Right Table | Join Key | Join Type |
|---|---|---|---|---|
| `order_detail` | `customer_id` | `customer_detail` | `id` | Left join |
| `order_detail` | `sku_id` | `sku_detail` | `id` | Left join |
| `order_detail` | `payment_id` | `payment_detail` | `id` | Left join |

All order rows match successfully to customer, SKU, and payment lookup records.

## Key KPIs

Calculated on valid orders where `is_valid = 1`:

| KPI | Value |
|---|---:|
| Total Sales | PKR 3,640,216,725.72 |
| Total Profit | PKR 815,577,053.72 |
| Valid Order IDs | 3,955 |
| Valid Line Items | 4,004 |
| Unique Buying Customers | 2,864 |
| Average Order Value | PKR 920,408.78 |
| Quantity Sold | 8,299 |
| Repeat Customer Rate | 13.97% |
| Data Date Range | 2021-01-07 to 2022-12-08 |

## Dashboard Pages

Recommended Google Looker Studio report structure:

1. Executive Overview
   - Total Sales, Total Profit, Total Orders, Average Order Value
   - Monthly Sales Trend
   - Profit Trend
   - Category-wise Sales
   - Top Products
   - Customer Analysis
   - Date, category, payment method, and customer segment controls

2. Product and Category Performance
   - Category revenue and margin
   - Top SKUs by sales, profit, and quantity
   - Year-over-year category performance
   - Product decline analysis

3. Customer and Payment Analysis
   - RFM segments
   - CLV tiers
   - Repeat vs one-time customers
   - Pending payment summary
   - Payment method distribution

Region-wise sales is not available from the current dataset because no region, city, state, country, latitude, longitude, address, or customer geography field exists in any supplied source file.

## Looker Studio Build Guide

See [docs/LOOKER_STUDIO_DASHBOARD_GUIDE.md](docs/LOOKER_STUDIO_DASHBOARD_GUIDE.md) for:

- How to connect each CSV file
- Recommended source setup
- Calculated fields
- Chart-by-chart dashboard layout
- Filters and date controls
- Styling guidance
- Region-wise sales limitation and required field

## Internship Report

See [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md) for the editable 1500-2000 word internship project report.

PDF version for submission: [docs/PROJECT_REPORT.pdf](docs/PROJECT_REPORT.pdf)

## Suggested Repository Structure

```text
Advanced-Sales-Analytics-using-Google-Looker-Studio/
  README.md
  customer_detail.csv
  order_detail.csv
  sku_detail.csv
  payment_detail.csv
  customer_detail.txt
  order_detail.txt
  sku_detail.txt
  payment_detail.txt
  database.sql
  generate_looker_data.py
  Merging and Analysis.ipynb
  Internship_Extended_Analysis.ipynb
  Sales_Dashboard.pdf
  dashboard/
    index.html
  looker_data/
    master_sales_data.csv
    kpi_summary.csv
    time_series.csv
    weekly_trends.csv
    product_performance.csv
    payment_analytics.csv
    pending_payment_summary.csv
    rfm_segments.csv
    clv_analysis.csv
    cohort_long.csv
    cohort_retention.csv
    market_basket.csv
    task1_mobiles_top5_2022.csv
    task2_others_sales_decrease.csv
    task3_pending_checkout_customers_2022.csv
    task4_weekend_vs_weekday_q4_2022.csv
    task5_sku_sales_decrease_top10.csv
    task6_category_monthly_trends_2022.csv
    *.png
  docs/
    LOOKER_STUDIO_DASHBOARD_GUIDE.md
    PROJECT_REPORT.md
    SUBMISSION_CHECKLIST.md
```

## Tools Used

- SQL for database schema and source-table interpretation
- Python and Pandas for cleaning, joining, and analytical exports
- Jupyter Notebook for reproducible analysis
- Google Looker Studio for dashboard visualization
- Google Sheets or CSV upload as Looker Studio data connectors

## Submission Checklist

See [docs/SUBMISSION_CHECKLIST.md](docs/SUBMISSION_CHECKLIST.md).
