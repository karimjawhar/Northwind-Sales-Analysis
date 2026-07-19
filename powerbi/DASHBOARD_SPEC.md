# Power BI Dashboard: Data Model & Build Reference

This documents the Power BI dashboard's data model, DAX measures, and page layout. Since `.pbix` files are binary and can't be viewed inline on GitHub, this file is the readable reference for what's inside `northwind_dashboard.pbix`, useful for reviewing the design without opening Power BI Desktop.


## 1. Import the data

Open Power BI Desktop, **Get Data > Text/CSV**, and import all five files from `data/processed/`:

- `fact_orders.csv` (609,283 rows, one row per order line item)
- `dim_customers.csv`
- `dim_products.csv`
- `dim_employees.csv`
- `dim_shippers.csv` (maps `ShipVia` IDs to readable carrier names)

**A note on `fact_orders[OrderDate]` and `[ShippedDate]`:** these import as Date/Time, not Date, since the source data includes timestamps. If you relate them directly to a plain Date table, the relationship will silently fail to match almost any rows (Power BI can only match a Date to a Date/Time when the time is exactly midnight). Add a date-only column instead:
```
OrderDateOnly = DATE(YEAR(fact_orders[OrderDate]), MONTH(fact_orders[OrderDate]), DAY(fact_orders[OrderDate]))
```
and relate `DateTable[Date]` to `fact_orders[OrderDateOnly]`, not to the raw `OrderDate` column.

## 2. Build the data model

In **Model view**, create these relationships (drag from the "many" side to the "one" side):

- `fact_orders[CustomerID]` → `dim_customers[CustomerID]`
- `fact_orders[ProductID]` → `dim_products[ProductID]`
- `fact_orders[EmployeeID]` → `dim_employees[EmployeeID]`

## 3. Create a Date table

`fact_orders` has raw dates but no dedicated date dimension, which you need for proper time intelligence (month names, year filters, etc). In Power BI:

1. **Modeling tab > New Table**, and paste:
```
DateTable = CALENDAR(MIN(fact_orders[OrderDate]), MAX(fact_orders[OrderDate]))
```
2. Add calculated columns to it: `Year = YEAR(DateTable[Date])`, `Month = FORMAT(DateTable[Date], "MMM YYYY")`, `MonthNum = MONTH(DateTable[Date])`
3. Relate `DateTable[Date]` to `fact_orders[OrderDate]`

## 4. DAX measures to create

In `fact_orders`, add these as new measures (Modeling tab > New Measure):

```
Total Revenue = SUM(fact_orders[line_revenue])

Total Orders = DISTINCTCOUNT(fact_orders[OrderID])

Total Customers = DISTINCTCOUNT(fact_orders[CustomerID])

Average Order Value = DIVIDE([Total Revenue], [Total Orders])

Revenue Last Month = CALCULATE([Total Revenue], DATEADD(DateTable[Date], -1, MONTH))

Revenue MoM Growth % = DIVIDE([Total Revenue] - [Revenue Last Month], [Revenue Last Month])
```

**Additional measures created while building out Pages 2 through 5:**
```
Repeat Customers = 
VAR CustomerOrderCounts =
    SUMMARIZE(
        fact_orders,
        fact_orders[CustomerID],
        "OrderCount", DISTINCTCOUNT(fact_orders[OrderID])
    )
RETURN
    COUNTROWS(FILTER(CustomerOrderCounts, [OrderCount] > 1))

Repeat Customer Rate % = DIVIDE([Repeat Customers], [Total Customers])

Avg Discount % = AVERAGE(fact_orders[Discount])

Avg Days to Ship = AVERAGEX(
    FILTER(fact_orders, NOT(ISBLANK(fact_orders[ShippedDate]))),
    DATEDIFF(fact_orders[OrderDate], fact_orders[ShippedDate], DAY)
)
```
`Repeat Customer Rate %` comes out to 100%, every one of the 93 customers in this dataset placed more than one order. That's an artifact of a large synthetic order volume spread across a small, fixed customer pool, not a real-world repeat-purchase pattern, noted here and in the main README so it isn't mistaken for an organic finding.

## 5. Pages to build

### Page 1: Executive Overview
- Four Card visuals across the top, one metric each: Total Revenue, Total Orders, Total Customers, Average Order Value. Use the plain "Card" visual (sometimes labeled "New card"), not Power BI's separate "KPI" visual, that one needs a trend axis and target value this project doesn't have.
- Line chart: Total Revenue by Month (use `DateTable[Month]` on the axis)
- Bar chart: Total Revenue by Category (from `dim_products[CategoryName]`)
- Slicer: Year, so the whole page can be filtered

### Page 2: Customer Analysis
- Table: Top 15 customers by revenue (`dim_customers[CompanyName]`, `Total Revenue`, `Total Orders`), sorted descending
- Map visual: Revenue by `dim_customers[Country]` (Power BI's built in map visual)
- Card: Repeat Customer Rate (reference the value from `outputs/tables/8_repeat_customer_rate.csv`, or recompute directly in DAX if you want it dynamic)

### Page 3: Product Analysis
- Bar chart: Top 10 products by revenue
- Donut chart: Revenue share by category
- Table: Average discount percent by category (from `outputs/tables/10_average_discount_given_by_category.csv`)

### Page 4: Employee Performance
- Bar chart: Total Revenue by `dim_employees[EmployeeName]`
- Bar chart: Orders Handled by employee
- Table: Average Order Value by employee, sorted descending

### Page 5: Operations
- Table or bar chart: Average days to ship, by shipping carrier (from `outputs/tables/6_order_fulfillment_time_by_shipping_carrier_operational_metric.csv`)
- Bar chart: Orders by `fact_orders[ShipCountry]`

## 6. Formatting

- Use a consistent color theme (View tab > Themes) rather than default Power BI colors
- Keep KPI cards at the top of every page for consistency
- Add a title text box to each page

## 7. Export

Save as `northwind_dashboard.pbix` and add it to the project root. Also export a PDF or a few screenshots of the finished dashboard to include in the README, since not everyone viewing your GitHub repo will have Power BI installed to open the `.pbix` file directly.
