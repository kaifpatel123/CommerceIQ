-- ==========================================
-- COMMERCEIQ: SQL BUSINESS ANALYTICS
-- Run against the commerceiq database.
-- ==========================================

-- Q1: Overall Business Performance
SELECT
    COUNT(DISTINCT i.invoice_id) AS total_orders,
    COUNT(DISTINCT i.customer_id) AS identified_customers,
    COUNT(DISTINCT ii.stockcode) AS unique_products,
    COUNT(*) AS transaction_records,
    SUM(ii.quantity) AS total_units_sold,
    SUM(ii.revenue) AS total_revenue,
    ROUND(
        SUM(ii.revenue) / NULLIF(COUNT(DISTINCT i.invoice_id), 0),
        2
    ) AS average_order_value
FROM invoice_items AS ii
JOIN invoices AS i ON i.invoice_id = ii.invoice_id;

-- Q2: Monthly Revenue Trends
-- Uses each row's original timestamp; December 2011 is a partial month.
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', source_invoiced_at)::date AS revenue_month,
        SUM(revenue) AS revenue
    FROM invoice_items
    GROUP BY DATE_TRUNC('month', source_invoiced_at)
),
monthly_with_previous AS (
    SELECT
        revenue_month,
        revenue,
        LAG(revenue) OVER (ORDER BY revenue_month) AS previous_month_revenue
    FROM monthly_revenue
)
SELECT
    revenue_month,
    revenue,
    ROUND(
        100.0 * (revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0),
        2
    ) AS month_over_month_change_pct
FROM monthly_with_previous
ORDER BY revenue_month;

-- Q3: Top Performing Products by Revenue
SELECT
    p.stockcode,
    p.description AS description,
    SUM(ii.quantity) AS units_sold,
    SUM(ii.revenue) AS total_revenue,
    COUNT(DISTINCT ii.invoice_id) AS total_orders
FROM invoice_items AS ii
JOIN products AS p ON p.stockcode = ii.stockcode
GROUP BY p.stockcode, p.description
ORDER BY total_revenue DESC
LIMIT 10;

-- Q4: Country-wise Revenue and Share
WITH country_revenue AS (
    SELECT
        c.country_name,
        SUM(ii.revenue) AS total_revenue
    FROM invoice_items AS ii
    JOIN invoices AS i ON i.invoice_id = ii.invoice_id
    JOIN countries AS c ON c.country_id = i.country_id
    GROUP BY c.country_name
)
SELECT
    country_name,
    total_revenue,
    ROUND(
        100.0 * total_revenue
        / NULLIF((SELECT SUM(revenue) FROM invoice_items), 0),
        2
    ) AS revenue_share_pct
FROM country_revenue
ORDER BY total_revenue DESC;

-- Q5: Top 10 Customers by Lifetime Revenue
-- Invoices without a customer ID are retained in the database but excluded here.
SELECT
    i.customer_id,
    COUNT(DISTINCT i.invoice_id) AS order_count,
    SUM(ii.quantity) AS units_purchased,
    SUM(ii.revenue) AS lifetime_revenue
FROM invoices AS i
JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
WHERE i.customer_id IS NOT NULL
GROUP BY i.customer_id
ORDER BY lifetime_revenue DESC
LIMIT 10;

-- Q6: Repeat Customer Analysis
-- A repeat customer is an identified customer with at least two distinct invoices.
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_id) AS order_count
    FROM invoices
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS identified_customers,
    COUNT(*) FILTER (WHERE order_count >= 2) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_count >= 2)
        / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_share_pct
FROM customer_orders;

-- Q7: Customers Who Have Not Purchased Recently
-- Assumption: inactive means no purchase in the 90 days ending on the
-- latest transaction date in this dataset (not the current calendar date).
WITH analysis_date AS (
    SELECT MAX(source_invoiced_at)::date AS as_of_date
    FROM invoice_items
),
customer_purchase_summary AS (
    SELECT
        i.customer_id,
        MAX(ii.source_invoiced_at)::date AS last_purchase_date,
        COUNT(DISTINCT i.invoice_id) AS order_count,
        SUM(ii.revenue) AS lifetime_revenue
    FROM invoices AS i
    JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
    WHERE i.customer_id IS NOT NULL
    GROUP BY i.customer_id
)
SELECT
    a.as_of_date,
    90 AS inactivity_threshold_days,
    COUNT(*) AS inactive_customers
FROM customer_purchase_summary AS c
CROSS JOIN analysis_date AS a
WHERE c.last_purchase_date <= a.as_of_date - INTERVAL '90 days'
GROUP BY a.as_of_date;

-- Inactive-customer detail list for follow-up analysis.
WITH analysis_date AS (
    SELECT MAX(source_invoiced_at)::date AS as_of_date
    FROM invoice_items
),
customer_purchase_summary AS (
    SELECT
        i.customer_id,
        MAX(ii.source_invoiced_at)::date AS last_purchase_date,
        COUNT(DISTINCT i.invoice_id) AS order_count,
        SUM(ii.revenue) AS lifetime_revenue
    FROM invoices AS i
    JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
    WHERE i.customer_id IS NOT NULL
    GROUP BY i.customer_id
)
SELECT
    c.customer_id,
    a.as_of_date,
    c.last_purchase_date,
    a.as_of_date - c.last_purchase_date AS days_since_purchase,
    c.order_count,
    c.lifetime_revenue
FROM customer_purchase_summary AS c
CROSS JOIN analysis_date AS a
WHERE c.last_purchase_date <= a.as_of_date - INTERVAL '90 days'
ORDER BY c.last_purchase_date, c.lifetime_revenue DESC;

-- Q8: Top 20 High-Value Inactive Customers
-- Rank identified customers with more than 90 inactive days by lifetime revenue.
WITH analysis_date AS (
    SELECT MAX(source_invoiced_at)::date AS as_of_date
    FROM invoice_items
),
customer_purchase_summary AS (
    SELECT
        i.customer_id,
        MAX(ii.source_invoiced_at)::date AS last_purchase_date,
        COUNT(DISTINCT i.invoice_id) AS order_count,
        SUM(ii.revenue) AS lifetime_revenue
    FROM invoices AS i
    JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
    WHERE i.customer_id IS NOT NULL
    GROUP BY i.customer_id
),
inactive_customers AS (
    SELECT
        c.customer_id,
        c.last_purchase_date,
        a.as_of_date - c.last_purchase_date AS days_since_purchase,
        c.order_count,
        c.lifetime_revenue
    FROM customer_purchase_summary AS c
    CROSS JOIN analysis_date AS a
    WHERE a.as_of_date - c.last_purchase_date > 90
)
SELECT
    customer_id,
    last_purchase_date,
    days_since_purchase,
    order_count,
    lifetime_revenue
FROM inactive_customers
ORDER BY lifetime_revenue DESC, customer_id
LIMIT 20;

-- Phase 5 Task 07: Customer Retention Segments
-- One-time: 1 order; occasional: 2-5; regular: 6-10; loyal: 11+ orders.
WITH customer_purchase_summary AS (
    SELECT
        i.customer_id,
        COUNT(DISTINCT i.invoice_id) AS order_count,
        MIN(ii.source_invoiced_at)::date AS first_purchase_date,
        MAX(ii.source_invoiced_at)::date AS last_purchase_date
    FROM invoices AS i
    JOIN invoice_items AS ii ON ii.invoice_id = i.invoice_id
    WHERE i.customer_id IS NOT NULL
    GROUP BY i.customer_id
),
classified_customers AS (
    SELECT
        customer_id,
        order_count,
        last_purchase_date - first_purchase_date AS purchase_span_days,
        CASE
            WHEN order_count = 1 THEN 'One-time'
            WHEN order_count BETWEEN 2 AND 5 THEN 'Occasional'
            WHEN order_count BETWEEN 6 AND 10 THEN 'Regular'
            ELSE 'Loyal'
        END AS customer_type
    FROM customer_purchase_summary
)
SELECT
    customer_type,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(purchase_span_days), 2) AS average_purchase_span_days
FROM classified_customers
GROUP BY customer_type
ORDER BY CASE customer_type
    WHEN 'One-time' THEN 1
    WHEN 'Occasional' THEN 2
    WHEN 'Regular' THEN 3
    ELSE 4
END;

-- Phase 5 Task 08: Top 5 Products by Unit Volume
SELECT
    p.stockcode,
    p.description AS description,
    SUM(ii.quantity) AS units_sold,
    SUM(ii.revenue) AS total_revenue,
    COUNT(DISTINCT ii.invoice_id) AS total_orders
FROM invoice_items AS ii
JOIN products AS p ON p.stockcode = ii.stockcode
GROUP BY p.stockcode, p.description
ORDER BY units_sold DESC
LIMIT 5;
