-- Run against commerceiq after applying schema.sql and loading the dataset.

-- Counts for each normalized table.
SELECT 'customers' AS table_name, COUNT(*) AS record_count FROM customers
UNION ALL
SELECT 'countries', COUNT(*) FROM countries
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'invoices', COUNT(*) FROM invoices
UNION ALL
SELECT 'invoice_items', COUNT(*) FROM invoice_items
ORDER BY table_name;

-- Core totals and distinct entities.
SELECT
    COUNT(*) AS transaction_rows,
    COUNT(DISTINCT invoice_id) AS invoices,
    COUNT(DISTINCT stockcode) AS products,
    SUM(quantity) AS total_quantity,
    SUM(revenue) AS total_revenue
FROM invoice_items;

SELECT COUNT(DISTINCT customer_id) AS unique_customers
FROM invoices
WHERE customer_id IS NOT NULL;

SELECT
    SUM(ii.revenue) / NULLIF(COUNT(DISTINCT i.invoice_id), 0) AS average_order_value
FROM invoice_items AS ii
JOIN invoices AS i ON i.invoice_id = ii.invoice_id;

-- Monthly revenue uses the original row timestamp rather than the canonical
-- invoice header timestamp.
SELECT
    DATE_TRUNC('month', source_invoiced_at)::date AS revenue_month,
    SUM(revenue) AS revenue
FROM invoice_items
GROUP BY DATE_TRUNC('month', source_invoiced_at)
ORDER BY revenue_month;

-- Revenue by country.
SELECT c.country_name, SUM(ii.revenue) AS revenue
FROM invoice_items AS ii
JOIN invoices AS i ON i.invoice_id = ii.invoice_id
JOIN countries AS c ON c.country_id = i.country_id
GROUP BY c.country_name
ORDER BY revenue DESC;

-- Top ten products by revenue.
SELECT p.stockcode, p.description, SUM(ii.revenue) AS revenue
FROM invoice_items AS ii
JOIN products AS p ON p.stockcode = ii.stockcode
GROUP BY p.stockcode, p.description
ORDER BY revenue DESC
LIMIT 10;

-- Top ten identified customers by revenue. NULL customer IDs are retained
-- on invoices but are not included in customer-level totals.
SELECT i.customer_id, SUM(ii.revenue) AS revenue
FROM invoice_items AS ii
JOIN invoices AS i ON i.invoice_id = ii.invoice_id
WHERE i.customer_id IS NOT NULL
GROUP BY i.customer_id
ORDER BY revenue DESC
LIMIT 10;

-- Referential integrity and business-rule checks. Every count should be zero.
SELECT 'orphan invoice customer' AS check_name, COUNT(*) AS failures
FROM invoices AS i
LEFT JOIN customers AS c ON c.customer_id = i.customer_id
WHERE i.customer_id IS NOT NULL AND c.customer_id IS NULL
UNION ALL
SELECT 'orphan invoice country', COUNT(*)
FROM invoices AS i
LEFT JOIN countries AS c ON c.country_id = i.country_id
WHERE c.country_id IS NULL
UNION ALL
SELECT 'orphan item invoice', COUNT(*)
FROM invoice_items AS ii
LEFT JOIN invoices AS i ON i.invoice_id = ii.invoice_id
WHERE i.invoice_id IS NULL
UNION ALL
SELECT 'orphan item product', COUNT(*)
FROM invoice_items AS ii
LEFT JOIN products AS p ON p.stockcode = ii.stockcode
WHERE p.stockcode IS NULL
UNION ALL
SELECT 'revenue calculation mismatch', COUNT(*)
FROM invoice_items
WHERE revenue <> quantity * unit_price
UNION ALL
SELECT 'line date outside invoice calendar date', COUNT(*)
FROM invoice_items AS ii
JOIN invoices AS i ON i.invoice_id = ii.invoice_id
WHERE ii.source_invoiced_at::date <> i.invoice_date::date;

-- Missing customer IDs are expected source data, not rejected invoices.
SELECT COUNT(*) AS invoices_without_customer_id
FROM invoices
WHERE customer_id IS NULL;

-- Distinct source row keys should equal transaction item rows.
SELECT
    COUNT(*) AS item_rows,
    COUNT(DISTINCT source_row_number) AS distinct_source_rows
FROM invoice_items;
