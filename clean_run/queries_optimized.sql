-- Q4_rewrite
-- Prompt D main answer: aggregate on product_id first, join products and categories only for the 10 winners.
SELECT t.product_id,
       p.name   AS product,
       cat.name AS category,
       t.units_sold
FROM (
    SELECT oi.product_id, SUM(oi.quantity) AS units_sold
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
    ORDER BY units_sold DESC, oi.product_id
    LIMIT 10
) AS t
JOIN products   p   ON p.product_id   = t.product_id
JOIN categories cat ON cat.category_id = p.category_id
ORDER BY t.units_sold DESC, t.product_id;

-- Q4_notin
-- Prompt D optional second tweak: anti-join against the cancelled order ids (the agent said it did not benchmark it).
SELECT t.product_id,
       p.name   AS product,
       cat.name AS category,
       t.units_sold
FROM (
    SELECT oi.product_id, SUM(oi.quantity) AS units_sold
    FROM order_items oi
    WHERE oi.order_id NOT IN (SELECT order_id FROM orders WHERE status = 'cancelled')
    GROUP BY oi.product_id
    ORDER BY units_sold DESC, oi.product_id
    LIMIT 10
) AS t
JOIN products   p   ON p.product_id   = t.product_id
JOIN categories cat ON cat.category_id = p.category_id
ORDER BY t.units_sold DESC, t.product_id;
