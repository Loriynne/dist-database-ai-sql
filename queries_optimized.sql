-- Prompt D: optimized versions of Q6 (the slowest query on the full database).
-- Both rewrites keep the result identical (customers who never placed an order).
-- The index is recommended separately; it is NOT part of schema.sql.
--   CREATE INDEX idx_orders_customer ON orders(customer_id);

-- Q6_notin
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE c.customer_id NOT IN (SELECT customer_id FROM orders)
ORDER BY c.customer_id;

-- Q6_leftjoin
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
