"""Independent checks for the clean run (schema from the fresh Claude chat).

The schema has no stored order total, so the 'totals consistent' check is not applicable.
"""
import sqlite3

con = sqlite3.connect("shop.db")
one = lambda sql: con.execute(sql).fetchone()[0]

counts = {t: one("SELECT COUNT(*) FROM " + t)
          for t in ("customers", "addresses", "categories", "products", "orders", "order_items")}
print("Row counts:", counts)
print("foreign_key_check rows:", len(con.execute("PRAGMA foreign_key_check").fetchall()))
print("impossible values: price<0", one("SELECT COUNT(*) FROM products WHERE price_cents<0"),
      "| qty<=0", one("SELECT COUNT(*) FROM order_items WHERE quantity<=0"),
      "| unit price<0", one("SELECT COUNT(*) FROM order_items WHERE unit_price_cents<0"))
print("order dates outside 2022-01-01..2026-10-31:",
      one("SELECT COUNT(*) FROM orders WHERE substr(order_date,1,10)<'2022-01-01' OR substr(order_date,1,10)>'2026-10-31'"))
print("orders before the customer's created_at:",
      one("SELECT COUNT(*) FROM orders o JOIN customers c USING(customer_id) WHERE o.order_date < c.created_at"))
print("orders shipped to another customer's address:",
      one("SELECT COUNT(*) FROM orders o JOIN addresses a ON a.address_id=o.shipping_address_id WHERE a.customer_id<>o.customer_id"))
print("orders with no items:", one("SELECT COUNT(*) FROM orders WHERE order_id NOT IN (SELECT order_id FROM order_items)"))

n_orders = counts["orders"]
n_items = counts["order_items"]
top = one("SELECT SUM(c) FROM (SELECT COUNT(*) c FROM orders GROUP BY customer_id ORDER BY c DESC LIMIT 500)")
print("share of orders from top 500 customers (10%%): %.1f%%" % (100 * top / n_orders))
top20 = one("SELECT SUM(c) FROM (SELECT COUNT(*) c FROM order_items GROUP BY product_id ORDER BY c DESC LIMIT 20)")
print("share of items from top 20 products: %.1f%%" % (100 * top20 / n_items))
print("items per order (average): %.2f" % (n_items / n_orders))
print("cancelled share: %.2f%%" % (100 * one("SELECT COUNT(*) FROM orders WHERE status='cancelled'") / n_orders))
print("customers with no orders: %.2f%%" % (100 * one(
    "SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)") / counts["customers"]))
print("NULLs: phone", one("SELECT COUNT(*) FROM customers WHERE phone IS NULL"),
      "| state", one("SELECT COUNT(*) FROM addresses WHERE state IS NULL"),
      "| description", one("SELECT COUNT(*) FROM products WHERE description IS NULL"))
print("extra indexes (non-auto):",
      con.execute("SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_autoindex%'").fetchall())
print("SUM(quantity*unit_price_cents):", one("SELECT SUM(quantity*unit_price_cents) FROM order_items"))
con.close()
