-- Prompt C output of the fresh Claude run, exactly as returned (comments are the one-line explanations).

-- Q1
-- Ten newest orders with the customer's name and the city of the order's shipping address.
SELECT o.order_id, o.order_date, c.first_name, c.last_name, a.city
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN addresses a ON a.address_id = o.shipping_address_id
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 10;

-- Q2
-- Per shipping country, the number of 2025 orders and their revenue in currency units, excluding cancelled orders.
SELECT a.country_code,
       COUNT(DISTINCT o.order_id)                 AS orders_2025,
       SUM(oi.quantity * oi.unit_price_cents) / 100.0 AS revenue_2025
FROM orders o
JOIN addresses a    ON a.address_id = o.shipping_address_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_date >= '2025-01-01' AND o.order_date < '2026-01-01'
  AND o.status <> 'cancelled'
GROUP BY a.country_code
ORDER BY revenue_2025 DESC;

-- Q3
-- Customers whose non-cancelled 2025 spend is above the average spend of customers who bought in 2025.
WITH spend AS (
    SELECT o.customer_id,
           SUM(oi.quantity * oi.unit_price_cents) AS total_cents
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_date >= '2025-01-01' AND o.order_date < '2026-01-01'
      AND o.status <> 'cancelled'
    GROUP BY o.customer_id
)
SELECT c.customer_id, c.first_name, c.last_name, s.total_cents / 100.0 AS total_spent
FROM spend s
JOIN customers c ON c.customer_id = s.customer_id
WHERE s.total_cents > (SELECT AVG(total_cents) FROM spend)
ORDER BY s.total_cents DESC;

-- Q4
-- The 10 products with the highest total quantity sold (cancelled orders excluded), with their category.
SELECT p.product_id, p.name AS product, cat.name AS category,
       SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN orders o      ON o.order_id = oi.order_id
JOIN products p    ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id
WHERE o.status <> 'cancelled'
GROUP BY p.product_id, p.name, cat.name
ORDER BY units_sold DESC, p.product_id
LIMIT 10;

-- Q5
-- Number of non-cancelled orders per month of 2025 (months with no orders do not appear).
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS orders
FROM orders
WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
  AND status <> 'cancelled'
GROUP BY month
ORDER BY month;

-- Q6
-- Customers with no matching row in orders, found with a LEFT JOIN and an IS NULL test.
SELECT c.customer_id, c.first_name, c.last_name, c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
