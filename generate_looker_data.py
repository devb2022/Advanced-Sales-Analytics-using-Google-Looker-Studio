"""
generate_looker_data.py
Parses all four .txt SQL INSERT files and exports CSVs to looker_data/
covering all 6 internship tasks.
Run from the project root directory.
"""
import ast, re, os, warnings
import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")
pd.set_option("display.float_format", "{:,.2f}".format)

OUTPUT_DIR = "looker_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── 1. Parse .txt files ───────────────────────────────────────────────────────
def parse_sql_insert(filepath):
    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("("):
                continue
            line = re.sub(r"[,;]\s*$", "", line)
            try:
                row = ast.literal_eval(line)
                rows.append(list(row))
            except (ValueError, SyntaxError):
                pass
    return rows

print("Loading data...")
df_customer = pd.DataFrame(parse_sql_insert("customer_detail.txt"), columns=["customer_id","registered_date"])
df_order    = pd.DataFrame(parse_sql_insert("order_detail.txt"),   columns=["order_id","customer_id","order_date","sku_id","price","qty_ordered","before_discount","discount_amount","after_discount","is_gross","is_valid","is_net","payment_id"])
df_sku      = pd.DataFrame(parse_sql_insert("sku_detail.txt"),     columns=["sku_id","sku_name","base_price","cogs","category"])
df_payment  = pd.DataFrame(parse_sql_insert("payment_detail.txt"), columns=["payment_id","payment_method"])

# ── 2. Type conversions ───────────────────────────────────────────────────────
df_order["order_date"]         = pd.to_datetime(df_order["order_date"])
df_customer["registered_date"] = pd.to_datetime(df_customer["registered_date"])
for col in ["price","qty_ordered","is_gross","is_valid","is_net","payment_id"]:
    df_order[col] = pd.to_numeric(df_order[col])
for col in ["before_discount","discount_amount","after_discount"]:
    df_order[col] = pd.to_numeric(df_order[col], errors="coerce")
df_sku["base_price"]     = pd.to_numeric(df_sku["base_price"], errors="coerce")
df_sku["cogs"]           = pd.to_numeric(df_sku["cogs"],       errors="coerce")
df_payment["payment_id"] = pd.to_numeric(df_payment["payment_id"])

# ── 3. Merge ──────────────────────────────────────────────────────────────────
df = (
    df_order
    .merge(df_sku,      on="sku_id",      how="left")
    .merge(df_customer, on="customer_id", how="left")
    .merge(df_payment,  on="payment_id",  how="left")
)
df["year"]       = df["order_date"].dt.year
df["month_id"]   = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.month_name()
df["day_name"]   = df["order_date"].dt.day_name()
df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
df["is_weekend"] = df["day_name"].isin(["Saturday","Sunday"]).astype(int)

df_valid = df[df["is_valid"] == 1].copy()
print(f"Merged: {df.shape[0]:,} rows | Valid: {df_valid.shape[0]:,} rows")

# ── Helper ────────────────────────────────────────────────────────────────────
def updown_check(delta):
    if delta < 0:   return "DOWN"
    elif delta > 0: return "UP"
    else:           return "FAIR"

# =============================================================================
# TASK 1 — Top 5 Mobiles & Tablets by qty in 2022
# =============================================================================
print("\n[Task 1] Top 5 Mobiles & Tablets by qty in 2022...")
mob_2022 = (
    df_valid[(df_valid["year"] == 2022) & (df_valid["category"] == "Mobiles & Tablets")]
    .groupby(["sku_name","category"], dropna=False)["qty_ordered"]
    .sum()
    .reset_index(name="total_qty")
    .sort_values("total_qty", ascending=False)
    .head(5)
    .reset_index(drop=True)
)
mob_2022["rank"] = mob_2022["total_qty"].rank(method="first", ascending=False).astype(int)
mob_2022.to_csv(os.path.join(OUTPUT_DIR, "task1_mobiles_top5_2022.csv"), index=False)
print(mob_2022[["rank","sku_name","total_qty"]].to_string(index=False))

# =============================================================================
# TASK 2 — Others category sales decrease (2021 vs 2022) — top 20
# =============================================================================
print("\n[Task 2] Others category sales decrease (2021 vs 2022)...")
others_2021 = (
    df_valid[(df_valid["year"] == 2021) & (df_valid["category"] == "Others")]
    .groupby(["sku_name","category"], dropna=False)["qty_ordered"]
    .sum().reset_index(name="qty_2021")
)
others_2022 = (
    df_valid[(df_valid["year"] == 2022) & (df_valid["category"] == "Others")]
    .groupby(["sku_name","category"], dropna=False)["qty_ordered"]
    .sum().reset_index(name="qty_2022")
)
others_merged = others_2021.merge(others_2022[["sku_name","qty_2022"]], on="sku_name", how="outer").fillna(0)
others_merged["category"] = others_merged["category"].fillna("Others")
others_merged["delta"]    = others_merged["qty_2022"] - others_merged["qty_2021"]
others_merged["growth_pct"] = np.where(
    others_merged["qty_2021"] == 0, 0,
    (others_merged["delta"] / others_merged["qty_2021"] * 100).round(2)
)
others_merged["remark"] = others_merged["delta"].apply(updown_check)
others_top20 = others_merged.sort_values("delta", ascending=True).head(20).reset_index(drop=True)
others_top20.to_csv(os.path.join(OUTPUT_DIR, "task2_others_sales_decrease.csv"), index=False)
print(f"Exported {len(others_top20)} products")

# =============================================================================
# TASK 3 — Customers who checked out but didn't pay in 2022
# =============================================================================
print("\n[Task 3] Checkout-but-no-payment customers in 2022...")
pending_customers = (
    df[(df["is_gross"] == 1) & (df["is_valid"] == 0) & (df["is_net"] == 0) & (df["year"] == 2022)]
    [["customer_id","registered_date"]]
    .drop_duplicates(subset=["customer_id"])
    .sort_values("customer_id")
    .reset_index(drop=True)
)
pending_export = pending_customers.copy()
pending_export["registered_date"] = pending_export["registered_date"].dt.strftime("%Y-%m-%d")
pending_export.to_csv(os.path.join(OUTPUT_DIR, "task3_pending_checkout_customers_2022.csv"), index=False)
print(f"Found {len(pending_customers):,} unique customers")

# =============================================================================
# TASK 4 — Weekend vs Weekday avg daily sales in Q4 2022
# =============================================================================
print("\n[Task 4] Weekend vs Weekday Q4 2022...")
q4 = df_valid[(df_valid["year"] == 2022) & (df_valid["month_id"].isin([10,11,12]))].copy()
q4["day_type"] = q4["day_name"].apply(lambda d: "Weekend" if d in ["Saturday","Sunday"] else "Weekday")

q4_daily = (
    q4.groupby(["month_id","month_name","order_date","day_type"])["before_discount"]
    .sum().reset_index()
)
q4_monthly = (
    q4_daily.groupby(["month_id","month_name","day_type"])["before_discount"]
    .mean().reset_index(name="avg_daily_sales").round({"avg_daily_sales": 2})
)
q4_overall = (
    q4_daily.groupby("day_type")["before_discount"]
    .mean().reset_index(name="avg_daily_sales").round({"avg_daily_sales": 2})
)
q4_overall["month_name"] = "Q4 Overall"
q4_overall["month_id"]   = 0

q4_export = pd.concat([q4_monthly, q4_overall[["month_id","month_name","day_type","avg_daily_sales"]]], ignore_index=True)
q4_export.to_csv(os.path.join(OUTPUT_DIR, "task4_weekend_vs_weekday_q4_2022.csv"), index=False)

wknd = q4_overall[q4_overall["day_type"]=="Weekend"]["avg_daily_sales"].values[0]
wkdy = q4_overall[q4_overall["day_type"]=="Weekday"]["avg_daily_sales"].values[0]
print(f"Weekend avg: PKR {wknd:,.0f}  |  Weekday avg: PKR {wkdy:,.0f}  |  Diff: {(wknd-wkdy)/wkdy*100:.1f}%")

# =============================================================================
# TASK 5 — Products with largest sales decrease 2021 vs 2022 (all cats, top 10)
# =============================================================================
print("\n[Task 5] Top 10 products with largest sales decrease (all categories)...")
sku_2021 = (
    df_valid[df_valid["year"]==2021].groupby("sku_name",dropna=False)["qty_ordered"]
    .sum().reset_index(name="qty_2021")
)
sku_2022 = (
    df_valid[df_valid["year"]==2022].groupby("sku_name",dropna=False)["qty_ordered"]
    .sum().reset_index(name="qty_2022")
)
sku_merged = sku_2021.merge(sku_2022, on="sku_name", how="outer").fillna(0)
sku_merged["delta"]      = sku_merged["qty_2022"] - sku_merged["qty_2021"]
sku_merged["growth_pct"] = np.where(
    sku_merged["qty_2021"]==0, 0,
    (sku_merged["delta"]/sku_merged["qty_2021"]*100).round(2)
)
sku_merged["remark"] = sku_merged["delta"].apply(updown_check)
top10_decrease = sku_merged.sort_values("delta", ascending=True).head(10).reset_index(drop=True)
top10_decrease.to_csv(os.path.join(OUTPUT_DIR, "task5_sku_sales_decrease_top10.csv"), index=False)
print(top10_decrease[["sku_name","qty_2021","qty_2022","delta"]].to_string(index=False))

# =============================================================================
# TASK 6 — Monthly category sales trend in 2022
# =============================================================================
print("\n[Task 6] Monthly category sales trend 2022...")
cat_monthly = (
    df_valid[df_valid["year"]==2022]
    .groupby(["year_month","category"],dropna=False)["qty_ordered"]
    .sum().reset_index(name="monthly_qty")
)
cat_monthly.to_csv(os.path.join(OUTPUT_DIR, "task6_category_monthly_trends_2022.csv"), index=False)
total_by_cat = cat_monthly.groupby("category")["monthly_qty"].sum().sort_values(ascending=False)
print("Top 5 categories by 2022 total qty:")
print(total_by_cat.head(5).to_string())

# =============================================================================
# MASTER dataset for Looker Studio
# =============================================================================
print("\nExporting master dataset...")
master = df.copy()
master["order_date"]      = master["order_date"].dt.strftime("%Y-%m-%d")
master["registered_date"] = master["registered_date"].dt.strftime("%Y-%m-%d")
master.to_csv(os.path.join(OUTPUT_DIR, "master_sales_data.csv"), index=False)

# Summary
print("\n" + "="*55)
print(f"{'FILE':<42} {'ROWS':>6}  {'KB':>6}")
print("="*55)
for fname in sorted(os.listdir(OUTPUT_DIR)):
    if fname.endswith(".csv"):
        fpath   = os.path.join(OUTPUT_DIR, fname)
        size_kb = os.path.getsize(fpath)/1024
        rows    = sum(1 for _ in open(fpath, encoding="utf-8")) - 1
        print(f"  {fname:<40} {rows:>6,}  {size_kb:>5.1f}")
print("="*55)
print("\nAll CSVs exported to looker_data/ — ready for Google Sheets upload!")
