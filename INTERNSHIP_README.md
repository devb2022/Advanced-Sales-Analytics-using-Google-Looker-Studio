# Internship Extended Analysis
## Advanced Sales Analytics — Extended Dashboard & KPI Project

> **This document covers the internship extension only.**  
> For the original training project, see [README.md](README.md).

---

## What's New vs the Original Project

| Feature | Original Project | This Extension |
|---|---|---|
| Data source | MySQL database via pymysql | Direct parsing of .txt SQL INSERT files (no DB needed) |
| Analysis depth | 5 SQL queries + basic Python charts | 7 full analysis sections (A–G) |
| Customer analytics | Pending-payment list only | RFM segmentation + CLV tiers + cohort retention |
| Product analytics | Others category decline + Mobiles top-5 | All 15 categories, market basket, lifecycle |
| Time series | Weekend vs weekday comparison | Full monthly/weekly trends, MoM growth, seasonality |
| Payment analytics | Top 5 methods | Distribution, pending rates, method × category |
| Export format | Single finaldataset.csv | 10 purpose-built CSVs + 1 master dataset |
| Looker Studio readiness | Manual upload | Structured looker_data/ folder, ready to upload |

---

## Dataset Description

Same four tables from the original training project — no new data was introduced.

### Tables

#### `customer_detail`
| Column | Type | Description |
|---|---|---|
| customer_id | VARCHAR | Unique customer identifier (e.g. C996508L) |
| registered_date | DATE | Date the customer registered on the platform |

#### `order_detail`
| Column | Type | Description |
|---|---|---|
| order_id | VARCHAR | Unique order identifier |
| customer_id | VARCHAR | FK → customer_detail |
| order_date | DATE | Date the order was placed |
| sku_id | VARCHAR | FK → sku_detail |
| price | INT | Unit price |
| qty_ordered | INT | Quantity ordered |
| before_discount | FLOAT | Total value before discount |
| discount_amount | FLOAT | Discount applied |
| after_discount | FLOAT | Revenue recognised (used for all monetary KPIs) |
| is_gross | INT | 1 = checkout was initiated |
| is_valid | INT | 1 = order confirmed/valid (used for sales analysis) |
| is_net | INT | 1 = payment completed |
| payment_id | INT | FK → payment_detail |

#### `sku_detail`
| Column | Type | Description |
|---|---|---|
| sku_id | VARCHAR | Unique product SKU |
| sku_name | VARCHAR | Product name |
| base_price | FLOAT | Listed base price |
| cogs | FLOAT | Cost of goods sold |
| category | VARCHAR | Product category (15 total) |

#### `sku_detail` — Categories
Appliances, Beauty & Grooming, Books, Computing, Entertainment, Health & Sports,
Home & Living, Kids & Baby, Men Fashion, Mobiles & Tablets, Others,
School & Education, Soghaat, Superstore, Women Fashion

#### `payment_detail`
| Column | Type | Description |
|---|---|---|
| payment_id | INT | Unique payment method ID |
| payment_method | VARCHAR | Method name (cod, Payaxis, jazzwallet, etc.) |

### Data Characteristics
- **Total rows** (merged): 5,764 orders × 19 columns
- **Date range**: July 2021 – December 2022 (~18 months)
- **Null values**: Zero nulls in the merged dataset
- **No intra-day timestamps** — hour-of-day analysis is not applicable

---

## Transformations Applied

Every step is implemented in `Internship_Extended_Analysis.ipynb`.

### 1. Data Loading
- Parsed all four `.txt` SQL INSERT files using Python's `ast.literal_eval` (no database connection required)
- Assigned column names matching the SQL schema

### 2. Type Conversions
- `order_date`, `registered_date` → `datetime64`
- Numeric columns (`price`, `qty_ordered`, `before_discount`, etc.) → `float64` / `int64`
- `payment_id` → `int64`

### 3. Four-Table Merge
Left-joined `order_detail → sku_detail → customer_detail → payment_detail` on their respective foreign keys, producing a single 19-column DataFrame.

### 4. Derived Time Columns
`year`, `month_id`, `month_name`, `day_name`, `year_month` extracted from `order_date`.

### 5. Valid Order Filter
`df_valid = df[df['is_valid'] == 1]` — all monetary and customer analyses use this subset.

### 6. RFM Enrichment (Section A)
- Recency: days between reference date and each customer's last order
- Frequency: count of orders per customer
- Monetary: sum of `after_discount` per customer
- Scores 1–5 via `pd.qcut` quintiles (with `duplicates='drop'` guard)
- Segment labels applied via rule-based function

### 7. Cohort Enrichment (Section B)
- First purchase month per customer computed as cohort key
- Period number = months since cohort (Period arithmetic on `pd.Period`)
- Retention matrix built via pivot and division by cohort size

### 8. Payment Analysis (Section C)
- Pending orders isolated as `is_gross=1, is_valid=0, is_net=0`
- Pending rate = pending orders / total gross orders × 100

### 9. Product YoY (Section D)
- Revenue aggregated by category for 2021 and 2022 separately, then merged
- YoY % = (rev_2022 − rev_2021) / rev_2021 × 100
- Market basket: category sets per customer, all pair combinations counted

### 10. Time-Series (Section E)
- Monthly aggregation via `dt.to_period('M')`
- MoM growth via `pct_change()`
- 3-month rolling revenue via `rolling(3)`
- Seasonal index = avg monthly revenue / overall monthly mean × 100

### 11. CLV (Section F)
- AOV = total_revenue / total_orders
- Lifespan = (last_order − first_order).days, clipped to minimum 1 day
- Annual frequency = total_orders / lifespan_years
- CLV = AOV × annual_freq × lifespan_years
- Single-order customers: CLV = AOV

### 12. Master Dataset (Section H)
- All RFM, CLV, and cohort columns merged back to the full 5,764-row order-level dataset
- Added: `is_weekend`, `gross_profit`, `discount_pct`

---

## KPIs Measured

| KPI | Formula |
|---|---|
| Total Revenue | `SUM(after_discount) WHERE is_valid=1` |
| Total Valid Orders | `COUNT(DISTINCT order_id) WHERE is_valid=1` |
| Unique Customers | `COUNT(DISTINCT customer_id) WHERE is_valid=1` |
| Average Order Value (AOV) | `Total Revenue / Total Orders` |
| Total Qty Sold | `SUM(qty_ordered) WHERE is_valid=1` |
| 2021 Revenue | `SUM(after_discount) WHERE year=2021 AND is_valid=1` |
| 2022 Revenue | `SUM(after_discount) WHERE year=2022 AND is_valid=1` |
| YoY Revenue Growth % | `(rev_2022 − rev_2021) / rev_2021 × 100` |
| YoY Order Growth % | `(ord_2022 − ord_2021) / ord_2021 × 100` |
| Repeat Customer Rate % | `% of customers with more than 1 order` |
| Pending Payment Rate % | `pending_orders / gross_orders × 100` |
| CLV (per customer) | `AOV × annual_freq × lifespan_years` |
| CLV Tier | `pd.qcut into Low / Medium / High thirds` |
| RFM Score | `concatenation of R + F + M scores (1–5 each)` |
| Retention Rate % (cohort) | `returning_customers / cohort_size × 100` |
| Seasonal Index | `avg_monthly_revenue / overall_mean × 100` |
| MoM Revenue Growth % | `(this_month − prev_month) / prev_month × 100` |
| Gross Profit | `after_discount − cogs` |
| Discount % | `discount_amount / before_discount × 100` |

---

## Output Files (`looker_data/`)

| File | Rows | Use in Looker Studio |
|---|---|---|
| `master_sales_data.csv` | 5,764 | Primary data source for all pages |
| `rfm_segments.csv` | ~1 per customer | Customer segment scorecard / pie chart |
| `cohort_retention.csv` | Wide pivot | Retention heatmap |
| `cohort_long.csv` | Long format | Retention line chart by cohort |
| `payment_analytics.csv` | Category × method | Payment page charts |
| `pending_payment_summary.csv` | Per category | Pending rate bar chart |
| `product_performance.csv` | Per category | YoY revenue comparison |
| `market_basket.csv` | Category pairs | Co-purchase heatmap / table |
| `time_series.csv` | Per month | Trend line, MoM bar chart |
| `weekly_trends.csv` | Per week | Weekly revenue chart |
| `clv_analysis.csv` | Per customer | CLV distribution, tier breakdown |
| `kpi_summary.csv` | 16 KPIs | Scorecard page |

---

## New Looker Studio Dashboard Pages

These are the five new pages to build on top of the existing dashboard.

---

### Page 1: Executive KPI Scorecard

**Purpose**: At-a-glance summary of the most important business metrics.

**Charts to add**:
- 4 Scorecards across the top row: Total Revenue / Total Orders / Unique Customers / AOV
- 2 Scorecards below: YoY Revenue Growth % / Pending Payment Rate %
- Bar chart: Revenue by Year (2021 vs 2022) side-by-side
- Pie chart: Order share by year
- Table: Full kpi_summary.csv with metric name, value, formula columns

**Data source**: `kpi_summary.csv`

**Filters**: Date range control (connect to master_sales_data.csv date field)

**Drill-downs**: Click on a category scorecard → filter entire page by that category

---

### Page 2: Customer Segmentation (RFM)

**Purpose**: Understand the customer base by behavioural segment and spending tier.

**Charts to add**:
- Scorecard row: Total Customers / Champions count / At Risk count / Lost count
- Horizontal bar chart: Customer count per segment (sorted by count)
- Bar chart: Average monetary value per segment
- Scatter chart: Recency (X) vs Frequency (Y), coloured by rfm_segment
- Table: Top 20 customers by monetary with RFM score and segment

**Data source**: `rfm_segments.csv` for segment summaries; `master_sales_data.csv` for the scatter

**Filters**:
- Segment dropdown (Champions / Loyal / At Risk / etc.)
- CLV tier dropdown (High / Medium / Low)

**Drill-downs**: Click on a segment bar → filter scatter and customer table to that segment

---

### Page 3: Cohort Retention & Customer Lifecycle

**Purpose**: Show how well the business retains customers month over month.

**Charts to add**:
- Heatmap table (use a Pivot Table in Looker): cohort_month as rows, period_number as columns, retention_rate_pct as values — apply conditional formatting green → red
- Line chart: Retention rate at period 1 for each cohort (shows trend in 1-month retention over time)
- Bar chart: New customers acquired per cohort month (from cohort_long.csv, period=0)
- Scorecard: Average 1-month retention rate across all cohorts

**Data source**: `cohort_long.csv`

**Filters**:
- Cohort month range
- Period number (0–12)

**Drill-downs**: Click on a cohort row → filter to show only that cohort's retention curve on the line chart

---

### Page 4: Payment Behavior & Pending Analysis

**Purpose**: Identify payment friction and which categories/methods have the highest abandonment.

**Charts to add**:
- Donut chart: Payment method share (top 6)
- Bar chart: Pending payment rate % by category (horizontal, sorted descending)
- Line chart: Monthly order volume for top 3 payment methods (stacked or multi-line)
- Bar chart: Pending rate % by payment method
- Scorecard: Total Pending Orders / Overall Pending Rate %
- Table: Pending payment summary by category with pending_orders + pending_value columns

**Data source**: `payment_analytics.csv`, `pending_payment_summary.csv`

**Filters**:
- Payment method dropdown
- Year filter (2021 / 2022)
- Category dropdown

**Drill-downs**: Click on a category in the pending bar chart → filter the payment method donut to show only that category's payment mix

---

### Page 5: Time-Series Trends & Seasonality

**Purpose**: Visualise revenue and order volume trends over the full 18-month window.

**Charts to add**:
- Line chart: Monthly revenue with 3-month rolling average overlay
- Bar chart (green/red): Month-over-Month growth % — green bars above 0, red below
- Bar chart: Orders by day of week (Monday–Sunday)
- Bar chart: Seasonal index by month (dashed reference line at 100)
- Scorecard row: Peak Month / Best YoY Growth Month / Slowest Month
- Area chart: Monthly unique customers

**Data source**: `time_series.csv`

**Filters**:
- Year filter (2021 / 2022 / Both)
- Date range control
- Category dropdown (connects to master_sales_data.csv for category-specific trends)

**Drill-downs**: Click on any monthly bar → filter master data to that month for a transaction-level table below the charts

---

## Live Dashboard Link

> **[TO BE FILLED IN]** — Paste your published Looker Studio URL here after publishing.

---

## Screenshots

> **[TO BE FILLED IN]** — Add screenshots of each dashboard page here after publishing.

---

---

## Looker Studio Build Guide

### Step 1: Upload CSVs to Google Sheets

1. Open [Google Drive](https://drive.google.com) and create a new folder called `looker_data`.
2. For each CSV in the `looker_data/` folder on your computer:
   - Click **New → File upload** in Google Drive
   - Select the CSV file
   - Once uploaded, right-click the file → **Open with → Google Sheets**
   - Google Sheets will create a Sheets version — this is your data source
3. Repeat for all 12 CSV files. Your most important sheet is `master_sales_data`.

> **Tip**: For large files (master_sales_data.csv), Google Sheets will ask to confirm. Click **OK**. Files under 10 MB upload without issues.

---

### Step 2: Connect Data Sources in Looker Studio

1. Go to [lookerstudio.google.com](https://lookerstudio.google.com) and click **Create → Report**.
2. In the data source picker, select **Google Sheets**.
3. Choose your Google Drive account → find the `looker_data` folder → select `master_sales_data`.
4. Click **Add** → **Add to Report**.
5. Repeat steps 2–4 for each additional sheet you need:
   - `rfm_segments` (for the RFM page)
   - `cohort_long` (for the Cohort page)
   - `payment_analytics` + `pending_payment_summary` (for the Payment page)
   - `time_series` (for the Time-Series page)
   - `kpi_summary` (for the KPI Scorecard page)

> **Tip**: You can blend `master_sales_data` with `rfm_segments` using `customer_id` as the join key if you need segment-level breakdowns on order-level charts.

---

### Step 3: Build Each Page — Specific Charts

#### Page 1 — Executive KPI Scorecard

1. Add a **Text** element at the top: "Executive KPI Scorecard".
2. Add 4 **Scorecard** widgets in a row:
   - **Total Revenue**: data source = `kpi_summary`, metric = `value` filtered to `kpi = Total Revenue (PKR)`
   - OR connect to `master_sales_data`: metric = `SUM(after_discount)`, filter `is_valid = 1`
   - **Total Orders**: `COUNT(DISTINCT order_id)` from `master_sales_data`
   - **Unique Customers**: `COUNT(DISTINCT customer_id)` from `master_sales_data`
   - **AOV**: `SUM(after_discount) / COUNT(DISTINCT order_id)`
3. Add 2 more Scorecards below: YoY Revenue Growth % and Pending Payment Rate %.
4. Add a **Bar chart**: dimension = `year`, metric = `SUM(after_discount)`. Style: two-colour bars.
5. Add a **Table**: connect to `kpi_summary`, show all three columns (`kpi`, `value`, `formula`). Sort by `kpi`.

#### Page 2 — Customer Segmentation (RFM)

1. Add 4 **Scorecards**: Total Customers, Champions count, At Risk count, Lost count.
   - Filter each by `rfm_segment = Champions` / `At Risk` / `Lost` using **Filter** property.
2. Add a **Horizontal Bar chart** (Bar chart → horizontal):
   - Data source: `rfm_segments`
   - Dimension: `segment`
   - Metric: `COUNT(customer_id)`
   - Sort by metric descending
3. Add a **Bar chart**: dimension = `segment`, metric = `AVG(monetary)`.
4. Add a **Scatter chart**:
   - Data source: `master_sales_data`
   - X-axis: `AVG(rfm_recency)`, Y-axis: `AVG(rfm_frequency)`
   - Dimension: `rfm_segment` (for colour)
5. Add a **Table**: top 20 customers sorted by `rfm_monetary`.

#### Page 3 — Cohort Retention

1. Add a **Pivot Table**:
   - Data source: `cohort_long`
   - Row dimension: `cohort_month`
   - Column dimension: `period_number`
   - Metric: `AVG(retention_rate_pct)`
   - In Style → **Heatmap**: enable, set colour range green (100%) → red (0%)
2. Add a **Line chart**:
   - Filter to `period_number = 1`
   - Dimension: `cohort_month`
   - Metric: `AVG(retention_rate_pct)`
3. Add a **Bar chart** for cohort sizes:
   - Filter to `period_number = 0`
   - Dimension: `cohort_month`
   - Metric: `SUM(customers)`

#### Page 4 — Payment Behavior

1. Add a **Donut chart** (Pie chart → donut style):
   - Data source: `payment_analytics`
   - Dimension: `payment_method`
   - Metric: `SUM(order_count)`
   - Limit slices to 6
2. Add a **Horizontal Bar chart**:
   - Data source: `pending_payment_summary`
   - Dimension: `category`
   - Metric: `pending_rate_pct`
   - Sort descending
3. Add a **Time series** (line chart):
   - Data source: `payment_analytics` (or `master_sales_data`)
   - Dimension: `year_month`
   - Breakdown dimension: `payment_method`
   - Metric: `SUM(order_count)`
   - Filter to top 3 methods only
4. Add Scorecards for Total Pending Orders and Overall Pending Rate %.

#### Page 5 — Time-Series Trends

1. Add a **Time Series chart** (built-in Looker time series):
   - Data source: `time_series`
   - Date dimension: `year_month`
   - Metrics: `revenue` (blue line) + `rolling_3m_revenue` (orange dashed)
2. Add a **Bar chart** for MoM growth:
   - Dimension: `year_month`
   - Metric: `mom_revenue_growth`
   - Style: conditional colours (green/red via style settings)
3. Add a **Bar chart** for day of week:
   - Data source: `master_sales_data`
   - Dimension: `day_name`
   - Metric: `COUNT(order_id)`
   - Sort: custom Monday → Sunday order
4. Add a **Scorecard** for peak revenue month:
   - Data source: `time_series`
   - Metric: `MAX(revenue)`

---

### Step 4: Add Filters, Date Range Controls, and Drill-Downs

#### Date Range Control
1. Click **Add a control → Date range control**.
2. Set the default range to **Custom** → `2021-07-01` to `2022-12-31`.
3. Connect it to `master_sales_data` by setting the **Date field** = `order_date`.
4. Place it in the top-right corner of every page.

#### Category Dropdown Filter
1. Click **Add a control → Drop-down list**.
2. Data source: `master_sales_data`, Control field: `category`.
3. Enable **Cross-filter** so clicking a category on one chart filters all other charts on the page.

#### Year Toggle
1. Add another **Drop-down list**, field: `year`.
2. Set default to "All years".

#### Drill-Down / Cross-Filter
1. On any chart, click **Style** → enable **Cross-filtering**.
2. Now clicking a bar/slice on one chart automatically filters all other charts on the same page that share the same data source.

---

### Step 5: Publish and Share

1. Once all pages are built, click the **Share** button (top right).
2. Choose **Manage access**.
3. Set to **Anyone with the link can view**.
4. Copy the link and paste it in the **Live Dashboard Link** section above in this README.
5. To embed in a website: click **File → Embed report** → copy the iframe code.
6. To export as PDF: click **File → Download → PDF** — useful for submission.

> **Tip**: After publishing, open the link in an incognito window to verify it loads correctly without requiring a Google login.

---

*Extended by internship candidate — original project by the same author.*
