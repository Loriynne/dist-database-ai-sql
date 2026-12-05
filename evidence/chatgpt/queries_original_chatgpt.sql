-- Q1: Join

SELECT o.order_id,
       o.order_date,
       c.first_name,
       c.last_name,
       c.city
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 10;


-- Q2: Aggregation

SELECT c.country,
       COUNT(o.order_id) AS order_count,
       ROUND(SUM(CASE
           WHEN o.status <> 'cancelled' THEN o.total_amount
           ELSE 0
       END), 2) AS total_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_date >= '2025-01-01'
  AND o.order_date < '2026-01-01'
GROUP BY c.country;


-- Q3: Subquery

SELECT c.customer_id,
       c.first_name,
       c.last_name,
       ROUND(SUM(o.total_amount), 2) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_date >= '2025-01-01'
  AND o.order_date < '2026-01-01'
  AND o.status <> 'cancelled'
GROUP BY c.customer_id, c.first_name, c.last_name
HAVING SUM(o.total_amount) > (
    SELECT AVG(customer_spending)
    FROM (
        SELECT SUM(o2.total_amount) AS customer_spending
        FROM orders o2
        WHERE o2.order_date >= '2025-01-01'
          AND o2.order_date < '2026-01-01'
          AND o2.status <> 'cancelled'
        GROUP BY o2.customer_id
    )
)
ORDER BY total_spent DESC;


-- Q4: Top-N

SELECT p.product_id,
       p.name,
       p.category,
       SUM(oi.quantity) AS total_quantity
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status <> 'cancelled'
GROUP BY p.product_id, p.name, p.category
ORDER BY total_quantity DESC, p.product_id
LIMIT 10;


-- Q5: Date filter

SELECT strftime('%Y-%m', order_date) AS order_month,
       COUNT(*) AS order_count
FROM orders
WHERE order_date >= '2025-01-01'
  AND order_date < '2026-01-01'
  AND status <> 'cancelled'
GROUP BY strftime('%Y-%m', order_date)
ORDER BY order_month;


-- Q6: Anti-join

SELECT c.customer_id,
       c.first_name,
       c.last_name,
       c.email
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;