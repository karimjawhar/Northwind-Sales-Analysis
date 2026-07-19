"""
Northwind Sales & Operations Analysis
Runs the SQL analysis queries against the Northwind SQLite database,
saves results as tables and charts, and exports clean, joined tables
for building the companion Power BI dashboard.
"""

import os
import re
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

DB_PATH = "data/raw/northwind.db"
SQL_PATH = "sql/analysis_queries.sql"
FIG_DIR = "outputs/figures"
TABLE_DIR = "outputs/tables"
PROCESSED_DIR = "data/processed"

for d in (FIG_DIR, TABLE_DIR, PROCESSED_DIR):
    os.makedirs(d, exist_ok=True)

sns.set_style("whitegrid")
plt.rcParams.update({"figure.facecolor": "white", "font.size": 11})

print("=" * 60)
print("NORTHWIND SALES & OPERATIONS ANALYSIS")
print("=" * 60)

conn = sqlite3.connect(DB_PATH)

# ============================================================
# 1. Parse and run each labeled query from the .sql file
# ============================================================
print("\n[1] Running SQL analysis queries...")

with open(SQL_PATH, "r") as f:
    sql_text = f.read()

# Split on the numbered comment headers so each query can be run and
# saved separately, keyed by its description.
blocks = re.split(r"-- -+\n-- (\d+)\. (.+?)\n", sql_text)
# blocks[0] is the file header/preamble, then triples of (number, title, query_sql)
queries = {}
for i in range(1, len(blocks), 3):
    num, title, query_sql = blocks[i], blocks[i + 1], blocks[i + 2]
    query_sql = re.sub(r"-- -+\n", "", query_sql).strip().rstrip(";")
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    queries[f"{num}_{slug}"] = (title, query_sql)

results = {}
for key, (title, query_sql) in queries.items():
    df = pd.read_sql(query_sql, conn)
    results[key] = df
    df.to_csv(f"{TABLE_DIR}/{key}.csv", index=False)
    print(f"  [{key}] {title}: {len(df)} rows")

print(f"\nSaved {len(queries)} query results to {TABLE_DIR}/")

# ============================================================
# 2. Sanity check charts
# ============================================================
print("\n[2] Generating charts...")

revenue_by_category = results["1_total_revenue_by_product_category"]
monthly_revenue = results["2_monthly_revenue_trend_with_a_running_total_window_function"]
top_customers = results["3_top_15_customers_by_total_revenue"]
employee_perf = results["4_employee_sales_performance"]

fig, axes = plt.subplots(2, 2, figsize=(15, 11))

axes[0, 0].barh(revenue_by_category["CategoryName"][::-1], revenue_by_category["total_revenue"][::-1], color="#3b82f6")
axes[0, 0].set_title("Total Revenue by Category")
axes[0, 0].set_xlabel("Revenue ($)")

axes[0, 1].plot(monthly_revenue["order_month"], monthly_revenue["monthly_revenue"], color="#3b82f6", linewidth=1.5)
axes[0, 1].set_title("Monthly Revenue Trend")
axes[0, 1].set_xlabel("Month")
axes[0, 1].set_ylabel("Revenue ($)")
n_ticks = len(monthly_revenue)
axes[0, 1].set_xticks(range(0, n_ticks, max(1, n_ticks // 8)))
axes[0, 1].tick_params(axis="x", rotation=45)

top10_customers = top_customers.head(10)
axes[1, 0].barh(top10_customers["CompanyName"][::-1], top10_customers["total_revenue"][::-1], color="#22c55e")
axes[1, 0].set_title("Top 10 Customers by Revenue")
axes[1, 0].set_xlabel("Revenue ($)")

axes[1, 1].barh(employee_perf["employee_name"][::-1], employee_perf["total_revenue"][::-1], color="#f59e0b")
axes[1, 1].set_title("Employee Sales Performance")
axes[1, 1].set_xlabel("Revenue ($)")

plt.tight_layout()
plt.savefig(f"{FIG_DIR}/sales_overview.png", dpi=150, bbox_inches="tight")
plt.close()
print(f"Saved: {FIG_DIR}/sales_overview.png")

# Running total chart, separately since it tells its own story
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(monthly_revenue["order_month"], monthly_revenue["running_total_revenue"], color="#8b5cf6", linewidth=2)
ax.set_title("Cumulative Revenue Over Time")
ax.set_xlabel("Month")
ax.set_ylabel("Cumulative Revenue ($)")
ax.set_xticks(range(0, n_ticks, max(1, n_ticks // 8)))
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/cumulative_revenue.png", dpi=150, bbox_inches="tight")
plt.close()
print(f"Saved: {FIG_DIR}/cumulative_revenue.png")

# ============================================================
# 3. Export clean fact/dimension tables for Power BI
# ============================================================
print("\n[3] Exporting clean tables for Power BI...")

fact_orders = pd.read_sql("""
    SELECT
        o.OrderID,
        o.CustomerID,
        o.EmployeeID,
        o.OrderDate,
        o.ShippedDate,
        o.ShipVia,
        o.ShipCountry,
        od.ProductID,
        od.UnitPrice,
        od.Quantity,
        od.Discount,
        ROUND(od.UnitPrice * od.Quantity * (1 - od.Discount), 2) AS line_revenue
    FROM Orders o
    JOIN "Order Details" od ON o.OrderID = od.OrderID
""", conn)
fact_orders.to_csv(f"{PROCESSED_DIR}/fact_orders.csv", index=False)

dim_customers = pd.read_sql("SELECT CustomerID, CompanyName, Country, City FROM Customers", conn)
dim_customers.to_csv(f"{PROCESSED_DIR}/dim_customers.csv", index=False)

dim_products = pd.read_sql("""
    SELECT p.ProductID, p.ProductName, c.CategoryName, p.UnitPrice AS list_price, p.Discontinued
    FROM Products p
    JOIN Categories c ON p.CategoryID = c.CategoryID
""", conn)
dim_products.to_csv(f"{PROCESSED_DIR}/dim_products.csv", index=False)

dim_employees = pd.read_sql("""
    SELECT EmployeeID, FirstName || ' ' || LastName AS EmployeeName, Title
    FROM Employees
""", conn)
dim_employees.to_csv(f"{PROCESSED_DIR}/dim_employees.csv", index=False)

dim_shippers = pd.read_sql("SELECT ShipperID, CompanyName AS ShipperName FROM Shippers", conn)
dim_shippers.to_csv(f"{PROCESSED_DIR}/dim_shippers.csv", index=False)

print(f"Saved fact_orders.csv ({len(fact_orders):,} rows), dim_customers.csv, dim_products.csv, dim_employees.csv, dim_shippers.csv to {PROCESSED_DIR}/")

conn.close()

print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
print(f"Total revenue analyzed: ${fact_orders['line_revenue'].sum():,.2f}")
print(f"Orders: {fact_orders['OrderID'].nunique():,}")
print(f"Customers: {dim_customers['CustomerID'].nunique()}")
print("All tables and charts saved to outputs/. Clean data for Power BI saved to data/processed/.")
