-- Final version after testing: Q2, Q3 and Q4 exclude cancelled orders.
-- Q1 (join): ten most recent orders with customer name and city.
-- Q1
SELECT o.order_id, o.order_date, c.first_name || ' ' || c.last_name AS customer_name, c.city
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 10;

-- Q2 (aggregation): for each country, number of orders and total revenue in 2025.
-- Q2
SELECT c.country, COUNT(*) AS orders, SUM(o.total_amount) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_date >= '2025-01-01' AND o.order_date < '2026-01-01'
  AND o.status <> 'cancelled'
GROUP BY c.country
ORDER BY revenue DESC;

-- Q3 (subquery): customers who spent more than the average customer in 2025.
-- Q3
SELECT c.customer_id, c.first_name, c.last_name, s.spent
FROM customers c
JOIN (SELECT customer_id, SUM(total_amount) AS spent
      FROM orders
      WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
        AND status <> 'cancelled'
      GROUP BY customer_id) s ON s.customer_id = c.customer_id
WHERE s.spent > (SELECT AVG(spent) FROM (SELECT SUM(total_amount) AS spent
                                         FROM orders
                                         WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
                                           AND status <> 'cancelled'
                                         GROUP BY customer_id))
ORDER BY s.spent DESC, c.customer_id;

-- Q4 (top-N): 10 best-selling products by quantity, with category (cancelled orders excluded).
-- Q4
SELECT p.product_id, p.name, p.category, SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status <> 'cancelled'
GROUP BY p.product_id, p.name, p.category
ORDER BY units_sold DESC, p.product_id
LIMIT 10;

-- Q5 (date filter): orders per month of 2025, excluding cancelled.
-- Q5
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS orders
FROM orders
WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
  AND status <> 'cancelled'
GROUP BY month
ORDER BY month;

-- Q6 (anti-join): customers who never placed an order.
-- Q6
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
ORDER BY c.customer_id;
