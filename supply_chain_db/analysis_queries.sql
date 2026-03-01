-- =============================================
-- Supply Chain Analysis Queries
-- Schema: sc
-- =============================================

SET search_path TO sc;

-- =====================================================
-- Monthly Sales & Revenue Trend
-- =====================================================

SELECT
    DATE_TRUNC('month', sale_date)::date AS month,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue
FROM sales
GROUP BY 1
ORDER BY 1;


-- =====================================================
-- Top 10 Products by Revenue
-- =====================================================

SELECT
    p.product_id,
    p.sku,
    p.product_name,
    p.category,
    SUM(s.quantity) AS units_sold,
    ROUND(SUM(s.quantity * s.unit_price), 2) AS revenue
FROM sales s
JOIN products p ON p.product_id = s.product_id
GROUP BY 1,2,3,4
ORDER BY revenue DESC
LIMIT 10;


-- =====================================================
-- Revenue by Category
-- =====================================================

SELECT
    p.category,
    SUM(s.quantity) AS total_units_sold,
    ROUND(SUM(s.quantity * s.unit_price), 2) AS total_revenue
FROM sales s
JOIN products p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;