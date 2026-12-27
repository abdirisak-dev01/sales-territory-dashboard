-- Sales Territory Dashboard: SQL queries (SQLite). Author: Abdirisak Omar
-- "This year" = 2026, "last year" = 2025. Analysis date: 2026-12-31.

-- name: territory_summary
-- Revenue per territory, this year vs last year, and how many accounts went quiet.
SELECT a.territory,
       COUNT(DISTINCT a.account_id)                                             AS accounts,
       ROUND(SUM(CASE WHEN o.order_date LIKE '2025%' THEN o.amount END), 2)     AS revenue_2025,
       ROUND(SUM(CASE WHEN o.order_date LIKE '2026%' THEN o.amount END), 2)     AS revenue_2026
FROM accounts a JOIN orders o ON o.account_id = a.account_id
GROUP BY a.territory
ORDER BY revenue_2026 DESC;

-- name: segment_summary
-- The same comparison by customer segment.
SELECT a.segment,
       COUNT(DISTINCT a.account_id)                                             AS accounts,
       ROUND(SUM(CASE WHEN o.order_date LIKE '2025%' THEN o.amount END), 2)     AS revenue_2025,
       ROUND(SUM(CASE WHEN o.order_date LIKE '2026%' THEN o.amount END), 2)     AS revenue_2026
FROM accounts a JOIN orders o ON o.account_id = a.account_id
GROUP BY a.segment
ORDER BY revenue_2026 DESC;

-- name: account_activity
-- One row per account: spend each year, last order, and how many product categories it buys.
SELECT a.account_id, a.account_name, a.segment, a.territory, a.rep_id, a.employees,
       ROUND(COALESCE(SUM(CASE WHEN o.order_date LIKE '2025%' THEN o.amount END), 0), 2) AS revenue_2025,
       ROUND(COALESCE(SUM(CASE WHEN o.order_date LIKE '2026%' THEN o.amount END), 0), 2) AS revenue_2026,
       MAX(o.order_date)                                                        AS last_order,
       CAST(julianday('2026-12-31') - julianday(MAX(o.order_date)) AS INTEGER)  AS days_since_order,
       COUNT(DISTINCT o.category)                                               AS categories_bought,
       GROUP_CONCAT(DISTINCT o.category)                                        AS categories
FROM accounts a LEFT JOIN orders o ON o.account_id = a.account_id
GROUP BY a.account_id;

-- name: category_mix
-- Revenue this year by product category.
SELECT category, ROUND(SUM(amount), 2) AS revenue_2026, COUNT(DISTINCT account_id) AS buying_accounts
FROM orders WHERE order_date LIKE '2026%'
GROUP BY category ORDER BY revenue_2026 DESC;

-- name: monthly_revenue
-- Revenue by month for the trend line.
SELECT substr(order_date, 1, 7) AS month, ROUND(SUM(amount), 2) AS revenue
FROM orders GROUP BY month ORDER BY month;
