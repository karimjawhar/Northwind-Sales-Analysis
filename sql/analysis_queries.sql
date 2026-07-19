-- ============================================================
-- Northwind Traders: Sales & Operations SQL Analysis
-- Database: SQLite (Northwind sample database, extended edition)
-- ============================================================

-- ------------------------------------------------------------
-- 1. Total revenue by product category
-- ------------------------------------------------------------
SELECT
    c.CategoryName,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_revenue,
    COUNT(DISTINCT od.OrderID) AS order_count
FROM "Order Details" od
JOIN Products p   ON od.ProductID = p.ProductID
JOIN Categories c ON p.CategoryID = c.CategoryID
GROUP BY c.CategoryName
ORDER BY total_revenue DESC;


-- ------------------------------------------------------------
-- 2. Monthly revenue trend, with a running total (window function)
-- ------------------------------------------------------------
SELECT
    strftime('%Y-%m', o.OrderDate) AS order_month,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS monthly_revenue,
    ROUND(
        SUM(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)))
        OVER (ORDER BY strftime('%Y-%m', o.OrderDate)),
    2) AS running_total_revenue
FROM Orders o
JOIN "Order Details" od ON o.OrderID = od.OrderID
GROUP BY order_month
ORDER BY order_month;


-- ------------------------------------------------------------
-- 3. Top 15 customers by total revenue
-- ------------------------------------------------------------
SELECT
    cu.CompanyName,
    cu.Country,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_revenue,
    COUNT(DISTINCT o.OrderID) AS total_orders
FROM Customers cu
JOIN Orders o           ON cu.CustomerID = o.CustomerID
JOIN "Order Details" od ON o.OrderID = od.OrderID
GROUP BY cu.CustomerID
ORDER BY total_revenue DESC
LIMIT 15;


-- ------------------------------------------------------------
-- 4. Employee sales performance
-- ------------------------------------------------------------
SELECT
    e.FirstName || ' ' || e.LastName AS employee_name,
    e.Title,
    COUNT(DISTINCT o.OrderID) AS orders_handled,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_revenue,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) / COUNT(DISTINCT o.OrderID), 2) AS avg_order_value
FROM Employees e
JOIN Orders o            ON e.EmployeeID = o.EmployeeID
JOIN "Order Details" od  ON o.OrderID = od.OrderID
GROUP BY e.EmployeeID
ORDER BY total_revenue DESC;


-- ------------------------------------------------------------
-- 5. Revenue by shipping country (geographic performance)
-- ------------------------------------------------------------
SELECT
    o.ShipCountry,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_revenue,
    COUNT(DISTINCT o.OrderID) AS total_orders
FROM Orders o
JOIN "Order Details" od ON o.OrderID = od.OrderID
GROUP BY o.ShipCountry
ORDER BY total_revenue DESC;


-- ------------------------------------------------------------
-- 6. Order fulfillment time by shipping carrier (operational metric)
-- Average days between OrderDate and ShippedDate
-- ------------------------------------------------------------
SELECT
    s.CompanyName AS shipper,
    COUNT(*) AS orders_shipped,
    ROUND(AVG(julianday(o.ShippedDate) - julianday(o.OrderDate)), 2) AS avg_days_to_ship
FROM Orders o
JOIN Shippers s ON o.ShipVia = s.ShipperID
WHERE o.ShippedDate IS NOT NULL
GROUP BY s.CompanyName
ORDER BY avg_days_to_ship;


-- ------------------------------------------------------------
-- 7. Products that have never been ordered (inventory / catalog insight)
-- ------------------------------------------------------------
SELECT
    p.ProductName,
    p.UnitsInStock,
    p.Discontinued
FROM Products p
LEFT JOIN "Order Details" od ON p.ProductID = od.ProductID
WHERE od.OrderID IS NULL;


-- ------------------------------------------------------------
-- 8. Repeat customer rate
-- (customers with more than one order, as a share of all customers who ordered)
-- ------------------------------------------------------------
WITH order_counts AS (
    SELECT CustomerID, COUNT(*) AS n_orders
    FROM Orders
    GROUP BY CustomerID
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS repeat_customer_pct
FROM order_counts;


-- ------------------------------------------------------------
-- 9. Top 10 products by revenue, with rank (window function)
-- ------------------------------------------------------------
SELECT
    ProductName,
    total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank
FROM (
    SELECT
        p.ProductName,
        ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_revenue
    FROM Products p
    JOIN "Order Details" od ON p.ProductID = od.ProductID
    GROUP BY p.ProductID
)
ORDER BY revenue_rank
LIMIT 10;


-- ------------------------------------------------------------
-- 10. Average discount given, by category
-- (are certain categories discounted more aggressively than others)
-- ------------------------------------------------------------
SELECT
    c.CategoryName,
    ROUND(AVG(od.Discount) * 100, 2) AS avg_discount_pct,
    COUNT(*) AS line_items
FROM "Order Details" od
JOIN Products p   ON od.ProductID = p.ProductID
JOIN Categories c ON p.CategoryID = c.CategoryID
GROUP BY c.CategoryName
ORDER BY avg_discount_pct DESC;
