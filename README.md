# 📊 Northwind Sales & Operations Analysis (SQL + Power BI)

A SQL and Power BI analytics project on the Northwind Traders sample database, covering revenue analysis, customer and employee performance, and shipping operations.

Unlike the other projects in this portfolio, this one is not a machine learning project. It demonstrates SQL querying (joins, aggregations, window functions, subqueries) and business intelligence dashboard design, skills that sit alongside the ML work rather than duplicating it.

## 📊 Dataset

- **Source:** Northwind Traders, Microsoft's well known sample database originally built for Access, used here in a SQLite edition extended with a larger, synthetically generated order volume for a more realistic analysis scale
- **Scale:** 16,282 orders, 609,283 order line items, 93 customers, 77 products across 8 categories, 9 employees, spanning 2012 to 2023
- **Note on the data:** because the order volume is synthetically extended rather than organic, a couple of the query results turn out to be artifacts of how the data was generated rather than genuine business insight, for example every customer in this dataset has more than one order, and every product has been ordered at least once. Both are noted honestly in the results below rather than presented as findings.

## 🛠️ Tech Stack

SQL (SQLite), Python, Pandas, Matplotlib, Seaborn, Power BI

## 📁 Project Structure

```
northwind-sales-analysis/
├── data/
│   ├── raw/
│   │   └── northwind.db
│   └── processed/
│       ├── fact_orders.csv
│       ├── dim_customers.csv
│       ├── dim_products.csv
│       └── dim_employees.csv
├── sql/
│   └── analysis_queries.sql
├── outputs/
│   ├── figures/
│   └── tables/
├── powerbi/
│   └── DASHBOARD_SPEC.md
├── analysis.py
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### Installation

```bash
git clone https://github.com/karimjawhar/northwind-sales-analysis.git
cd northwind-sales-analysis

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

**A note on file size:** `data/processed/fact_orders.csv` is about 49MB (609,283 rows). That's fine for a normal `git push`, GitHub's hard limit is 100MB per file, but it is too large for GitHub's drag and drop web uploader, which caps at 25MB per file. Push this project with git rather than the web uploader.


### Running the Analysis

```bash
python analysis.py
```

This runs all 10 SQL queries in `sql/analysis_queries.sql` against the database, saves each result to `outputs/tables/`, generates summary charts in `outputs/figures/`, and exports clean fact and dimension tables to `data/processed/` for the Power BI dashboard.

### Building the Power BI Dashboard

See `powerbi/DASHBOARD_SPEC.md` for the full build spec, including the data model, DAX measures, and page by page layout.

## 📈 SQL Analysis

Ten queries covering the core questions a sales and operations analyst would ask, all in `sql/analysis_queries.sql`:

1. Total revenue by product category
2. Monthly revenue trend, with a running total using a window function
3. Top 15 customers by revenue
4. Employee sales performance
5. Revenue by shipping country
6. Order fulfillment time by shipping carrier
7. Products that have never been ordered
8. Repeat customer rate
9. Top 10 products by revenue, ranked with a window function
10. Average discount given, by category

These deliberately go beyond simple `SELECT` and `GROUP BY`: query 2 and 9 use window functions (`SUM() OVER`, `RANK() OVER`), query 6 uses date arithmetic, query 7 uses a `LEFT JOIN` to find an absence, and query 8 uses a common table expression (CTE).

## 📊 Results

**Total revenue analyzed:** $448,386,633 across 16,282 orders

**Revenue by category:** Beverages is the top category at $92.2M, followed by Confections ($66.3M) and Meat/Poultry ($64.9M). The bottom two categories, Produce and Grains/Cereals, still each cleared $28M+, so revenue is fairly evenly spread across the catalog rather than concentrated in one or two categories.

**Shipping performance:** all three carriers perform similarly, averaging 7.78 to 7.92 days to ship, a gap of under 3.5 hours between the fastest (United Package) and slowest (Speedy Express). No carrier stands out as a clear underperformer.

**A note on two "too clean" results:** the repeat customer rate came back at 100% (all 93 customers placed more than one order), and the unordered products query returned zero rows. Both are consistent with a dataset where a large synthetic order volume was spread across a small, fixed set of customers and products, rather than a reflection of real purchasing behavior. In a genuine production dataset, I would expect to see some one time customers and some slow moving catalog items, and would treat results this clean as a signal to double check the data before reporting it, the same instinct that caught real data leakage bugs in two other projects in this portfolio.

## 📈 Visualizations

1. **Sales Overview** (`outputs/figures/sales_overview.png`): revenue by category, monthly revenue trend, top 10 customers, employee performance, all in one view
2. **Cumulative Revenue** (`outputs/figures/cumulative_revenue.png`): running total of revenue over the full 2012 to 2023 period

## 🖥️ Power BI Dashboard

The companion Power BI dashboard (`northwind_dashboard.pbix`), built following `powerbi/DASHBOARD_SPEC.md`, includes five pages: Executive Overview, Customer Analysis, Product Analysis, Employee Performance, and Operations, with KPI cards, a proper date dimension table, and DAX measures for revenue, order count, repeat customer rate, and month over month growth.

![Executive Overview page](powerbi/screenshots/executive_overview.png)

![Product Analysis page](powerbi/screenshots/product_analysis.png)

See `powerbi/DASHBOARD_SPEC.md` for the full data model, every DAX measure, and page by page build notes, useful since `.pbix` files can't be viewed directly on GitHub.

## 🎯 Key Achievements

✅ Wrote 10 SQL queries against a real multi table relational database, covering joins across up to four tables, window functions, CTEs, and date arithmetic
✅ Identified and documented dataset characteristics that could mislead reporting if taken at face value, rather than presenting synthetic data artifacts as genuine business insight
✅ Built a clean, exported data model (fact and dimension tables) ready for BI tooling
✅ Designed a full Power BI dashboard specification: data model, DAX measures, and a five page layout
✅ Applied the same "verify before you trust the result" habit used to catch data leakage in two other projects in this portfolio, this time to a BI reporting context rather than a machine learning one

## 🔧 Future Improvements

- Connect Power BI directly to the SQLite database via ODBC instead of static CSV exports, so the dashboard refreshes automatically
- Add row level security to the Power BI model to simulate a real multi department reporting setup
- Extend the SQL analysis with cohort based customer retention analysis rather than a simple repeat purchase count

## 📄 License

This project uses Microsoft's publicly available Northwind sample database for educational and portfolio purposes.

## 👤 Author

Karim Jawhar
[LinkedIn](https://linkedin.com/in/karim-jawhar-027916245) | [GitHub](https://github.com/karimjawhar)
