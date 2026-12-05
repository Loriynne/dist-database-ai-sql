-- ChatGPT optimized query

SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;

-- ChatGPT recommended index

CREATE INDEX idx_orders_customer_id
ON orders(customer_id);